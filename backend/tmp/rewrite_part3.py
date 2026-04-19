import os

file_path = r"f:\开发项目\接单\SZY\论文\SmartEstate智能物业管理系统设计与实现.md"

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_content = """## 第4章  系统总体与核心架构设计

为了抵御业务工程随着规模扩展而产生的代码腐化，系统在顶层架构规划中采用了严密的模块化及领域分隔设计。

### 4.1 分层依赖关系与领域驱动架构(DDD)实践

由于系统规划涵盖17个细分业务模块，采用领域驱动设计（DDD）划分“有界上下文（Bounded Context）”是降低系统复杂度的关键手段。

![图4.1 SmartEstate AI物业管理系统总体架构图](./figures/system_architecture.svg)

系统由展示层（前端React平台及移动端）发起请求，经FastAPI微服务网关层及鉴权路由中间件后，按职责分配至各个自治的业务领域模块中。以品控检查模块为例，其子目录结构如下：
```
modules/qa_inspection/
├── domain/      # 核心实体(Entity)、值对象(Value Object)及防腐枚举定义
├── use_cases/   # 核心业务调度逻辑，如“考核评分计算”、“异常状态流转”
├── api/         # 接口呈现与FastAPI路由器
└── schemas.py   # 数据传输对象（DTO）定义与Pydantic验证
```
这种结构充分践行了整洁架构的单向依赖原则：外层交付单元（API路由层）始终指向内层抽象（业务用例层Use Cases），并最终依赖最内层的核心领域模型（Domain Entities）。所有涉及持久化存储（如SQLAlchemy的ORM映射）及与外部AI模型接口通信的具体代码交互实现，均剥离至最外围的基础设施层（Infrastructure）以提供反向控制倒置（IoC）承载服务，严禁反向污染内部业务基调。

![图4.2 Clean Architecture分层依赖关系图](./figures/clean_architecture.svg)

### 4.2 服务端统一端到端体系构建

针对系统面临的多端口交付需求（管理调度中心大屏、维保人员手持端、业主自助设备），后端摒弃了多套重复接口设计，通过构建统一的RBAC鉴权路由前缀集来隔离不同角色的数据视图。
在性能承载层：
*   采用了基于Gunicorn搭载Uvicorn运行的混合工作进程配置，以高效支撑ASGI异步应用的生命周期；
*   为适配大模型的非阻塞通信与高速地理空间寻径诉求，关系型数据库层全量引入了`asyncpg`异步高并发连接池驱动，从底层杜绝了数据库IO操作引起的线程阻塞。

### 4.3 混合型（属性与空间）数据库实体建模

针对社区治理的高频流转及地理拓扑分析需求，系统设计的实体关系（Entity-Relationship）不仅包含基础的房屋属性、人员档案，还融入了流转执行凭证（工单事件）与空间向量参数。

![图4.3 核心数据库实体关系图](./figures/database_er.svg)

系统核心表结构设计如下：
1.  **静态资产与鉴权核心集**：以`property_houses`（房屋实体）和`property_owners`（人员体系）构成枢纽。一条房产记录包含楼栋门牌坐标等物理空间属性，并允许依据产权或租赁关系挂载多任业主档案。
2.  **动态事件扩展流**：通过关联派生的业务表结构，包括配置了PostGIS原生空间列`location_geom`的工单调度表（`repair_orders`）；支撑大额财务审计账期的日结高频收支表（`fee_bills`）；以及具备脱敏加密溯源记录以支撑社情民意监控的底层文本集（`sentiment_logs`）。
上述严密的主外键约束与空间关系数据基建，有效支撑了系统千万级数据体量的联合检索及邻近工种寻路的性能扩展验证。

---

## 第5章  长尾业务治理与AI智能调度能力实现

系统的智能化水平并非仅体现于简单的仪表看板，更在于其能否在基层业务流程中承担实质性的研判与审核动作。本章重点解析SmartEstate系统中实现自动化提效的各类核心智能技能(Smart AI Skills)模块的具体工程逻辑与调度原理。

### 5.1 多模态报修智能研判：规范化提报与工单量化派发

在物业实务中，业主提交的报修常伴随残缺图片（如渗水剥落的墙皮）和非专业表述。传统流转模式下，必须依赖各级客服进行研判验证并转派工单，过程冗长且容易造成沟通断层。系统植入了`MultimodalRepairSkill` 模块截断人工过滤环节。

![图5.1 多模态报修AI技能执行流程图](./figures/ai_skill_flow.svg)

当上报的图文经过网关层Pydantic验证后，转为受签名的安全URL序列并投递至视觉大语言模型：

```python
# MultimodalRepairSkill 核心分析控制块
prompt = f"""
你是一名具备20年高层建筑排查维修经验的总工程师。
根据用户提交的破损部位照片及附注文字，请输出符合以下JSON骨架格式的结构化数据：
1. 判断设备的资产分类归属（可选：给排水管线/电气设备/建筑主体/消防设施/弱电智能等）。
2. 定性故障的严重程度评估（轻微日常维保/中度部件更换/重度抢修/隔离性极速险情）。
3. 罗列现场排查检修推荐必须携带的专业工程器械和耗材清单。
业主附言：{description}
"""
# 通过Infrastructure内封装统一调用层发起请求，避免业务层处理HTTP异常细节
response_content = await self.ai_client.create_vision_completion(
    image_url=image_url,
    prompt=prompt,
    response_format={"type": "json_object"}
)
```

系统获取JSON数据后，将预测分类并入派发规则引擎。结合PostGIS引擎（`ST_DWithin`边界距离检索算法）在运维地图底座上匹配空闲范围内的最优待命工人，随后通过移动端即时下推工单及包含器材备件的随行提示表，大幅减少了反复确认工单详情的过程。

![图5.2 报修工单全流程处理时序图](./figures/work_order_flow.svg)

### 5.2 违规图纸合规智审：基于图文视觉防范隐蔽拆改险情

在二次装修等隐蔽工程审批阶段，针对管理层面的人工审查视听死角，系统引入了`RenovationReviewSkill` 智能监管模块。
基于定制的装修违章风控提示词规范与预设合规检查底册，大模型对业主上传的复杂水电路图和改建说明进行扫描解析：

```python
# RenovationReviewSkill 合规识别评估流的核心逻辑
async def execute_stream(self, input_data: RenovationInput, **kwargs) -> AsyncGenerator[str, None]:
        prompt = f"""
        你是一位严格遵守《住宅室内装饰装修管理办法》且具备执业鉴定资质的结构监理。
        请仔细审查下列申请设计意向及相关施工平面图：
        重点评估拦截点：
        1. 检查是否存在破坏、私自挖凿或削薄承重墙、抗震剪力墙结构的行为动作线索。
        2. 监控给排水主管道、入户管道是否发生异常严重位移以防导致不可抗水患向相邻租户渗透索赔。
        用户填报的改造申请声明：{input_data.description}
        """
        # 以数据片段(Chunk)的形式对结果进行流式接力返回
        async for chunk in self.ai_client.create_stream_vision_completion(...):
            yield chunk
```
该模块产出的数百字合规分析报告如果采用同步传输会造成请求等待卡死，通过运用Server-Sent Events (SSE) 协议直接打通前后端的流水线展现通道，界面以文本打字形式渐进宣读审核细节结论，既削减了管理者的焦躁等待体感也强化了防串改溯源。

### 5.3 监理与品质现场考核：量化视觉与考评关联闭环体系

针对外包保洁质量管控面临的人工随机抽检成效低、判定尺度虚浮的问题。系统上线了`CleaningAssessmentSkill`和`GreeneryAssessmentSkill`，推行强制电子打卡验证机制。环境作业员需利用移动设施在指定责任楼道网格及公共植物区提交工作成果图，后置模型根据地面水痕残留、大面积垃圾堆叠度及保洁车盖溢出状态进行特定维度的视觉对象拆解。模型依据量程给出洁净指数及其推导扣分项目条目，并对接人员当日考核计件账册计算，通过技术实现了监督管理的彻底数字化闭环与客观化验证确认。

### 5.4 财务审计与图表洞察穿透：分析大数据的自动化简报撰写

传统冰冷的数据集对管理层缺少决策参考启发。依靠系统中台的`FinancialAnalysisSkill`，模型直接吞吐后台查询封装后的JSON统计明细数据集（包含公摊计费变动及账单超收率波动）。它依托逻辑分析能力与数据切片理解规则，不仅自动总结诸如催收费跌幅与特定设备能耗偏离的问题，还自动拼装能够指导React组件引擎生成图表的Echarts配置项，把冰冻的流水自动生成具备指标跌落归因的高质量Markdown诊断长图文呈现看板，直观转化为对内部财会运营控制的决策依据工具箱。

### 5.5 社区舆情与诉求降噪提取：群体性隐藏焦虑意图抽取分类

面对论坛及反馈意见板的日均庞大数据规模，`SentimentAnalysisSkill` 运用了后台并发分析队列机制处理群访舆情宣泄信息。首先对其进行情绪极性评估（设定Scope指标），其次核心在于从繁杂表述中识别提纯高频雷达话题（提炼诸如“地库车辆无序停放”、“下水主管恶臭返流”等核心主题聚类标签）。针对突发且带有情绪探底拐点的极性聚集主题群组，内部后端利用预警调度接口即时唤起异常广播发往领导的即时终端控制枢纽遏制危机恶化与扩展。

### 5.6 社区运营最高阶策略调度与支持：依据事件时序演进抛出建议预测指令

此支持模块`DecisionSupportSkill` 构建在多端收集沉淀的历史库之上（如特定周期报修频度峰值与水电气用量消耗偏移波形）。模型经数据汇演运算不仅发出静态超额预警，更能进一步制定具有动态预防前置性的系统调拨批次方案（如要求将管线疏通清淤时间点提前下发），将管理范式从后置的事故维保直接升级跨度为基于趋势概率前置预防动作执行体系。
"""

# find start and end
start_idx = -1
end_idx = -1

for i, line in enumerate(lines):
    if line.strip() == "## 第4章  系统总体与核心架构设计":
        start_idx = i
    elif line.strip() == "## 第6章  系统开发、部署与性能验证":
        end_idx = i

if start_idx != -1 and end_idx != -1:
    new_lines = [line + '\n' for line in new_content.split('\n')]
    if new_lines and new_lines[-1] == '\n':
        new_lines.pop()
    
    final_lines = lines[:start_idx] + new_lines + ['\n'] + lines[end_idx:]
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(final_lines)
    print("Part 3 replacement complete. Replaced lines {} to {}".format(start_idx, end_idx))
else:
    print("Could not find delimiters for Part 3. start_idx: {}, end_idx: {}".format(start_idx, end_idx))
