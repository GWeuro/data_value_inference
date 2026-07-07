import asyncio
import json
from sqlalchemy.future import select
from app.db.session import SessionLocal, Base, engine
from app.models.project import Project, BusinessBrief, ProjectStage
from app.models.job import InferenceJob, RawField, JobStatus, InputType
from app.models.opportunity import OpportunityCard, BusinessObject
from app.models.valuation import DataGap, ValuationVariable
from app.models.user import User
from app.models.llm import InferenceResult
from app.models.report import Report, AssetVersion
from app.core.security import hash_password

async def main():
    # 0. Recreate database tables to sync schema with current model definitions
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    print("Recreated all database tables successfully.")

    async with SessionLocal() as session:
        # 1. Ensure user 'gawain' exists
        result = await session.execute(select(User).where(User.username == "gawain"))
        user = result.scalar_one_or_none()
        if not user:
            user = User(username="gawain", hashed_password=hash_password("weijia"), is_active=True)
            session.add(user)
            print("Seeded user: gawain")

        # 2. Cleanup existing state-grid-project if any
        result = await session.execute(select(Project).where(Project.id == "state-grid-project"))
        existing_proj = result.scalar_one_or_none()
        if existing_proj:
            await session.delete(existing_proj)
            print("Cleaned up existing project 'state-grid-project'")
            
        result = await session.execute(select(InferenceJob).where(InferenceJob.id == "state-grid-project"))
        existing_job = result.scalar_one_or_none()
        if existing_job:
            await session.delete(existing_job)
            print("Cleaned up existing job 'state-grid-project'")

        await session.commit()

        # 3. Create Project
        project = Project(
            id="state-grid-project",
            name="国网输电通道误报治理",
            client_name="国家电网",
            industry="电力运检",
            delivery_mode="standard",
            stage=ProjectStage.cards_confirmed,
            owner="高唯"
        )
        session.add(project)

        # 4. Create BusinessBrief
        brief = BusinessBrief(
            project_id="state-grid-project",
            goal="降低输电通道监控隐患告警的误报率，拦截无效告警，减少一线核查工时浪费",
            target_kpi="隐患告警误报拦截率",
            current_decision_process="人工核查人员每日对视频监控系统产生的告警逐一核查，结合气象、工作票等信息判断是否为误报",
            decision_frequency="实时",
            cost_of_error="一线班组每天花费大量时间核查无效告警（误报），导致人力浪费，或因漏报导致输电线路安全事故",
            current_data_sources=json.dumps([
                { "code": "SRC-01", "name": "输电通道视频监控系统", "status": "已确认" },
                { "code": "SRC-02", "name": "微气象监测系统", "status": "已确认" },
                { "code": "SRC-03", "name": "运检管理系统(工作票)", "status": "已确认" },
                { "code": "SRC-04", "name": "历史告警与复核系统", "status": "已确认" },
                { "code": "SRC-05", "name": "无人机巡检核查系统", "status": "部分可用" }
            ]),
            review_status="confirmed"
        )
        session.add(brief)
        await session.flush()

        # 5. Create InferenceJob (compatible with P05/P06 flow)
        job = InferenceJob(
            id="state-grid-project",
            name="国网输电通道误报治理",
            input_type=InputType.paste,
            raw_input="tower_id, alarm_id, alarm_time, alarm_type, humidity, wind_speed, work_ticket_id, work_status, review_result, labor_hours, video_stream_status, drone_verification_status, camera_id, fire_danger_index, line_name",
            goals=json.dumps(["降低误报率", "减少工时浪费"]),
            scenario_ids=json.dumps(["base"]),
            status=JobStatus.succeeded,
            field_count=15
        )
        session.add(job)
        await session.flush()

        # 6. Create RawFields
        fields_data = [
            ("tower_id", "IDENTITY", "识别隐患关联杆塔"),
            ("alarm_id", "IDENTITY", "标识原始告警事件"),
            ("alarm_time", "TIME", "告警触发时间戳"),
            ("alarm_type", "BEHAVIOR", "告警隐患类型描述"),
            ("humidity", "STATUS", "环境相对湿度数值"),
            ("wind_speed", "STATUS", "风速风向监测数值"),
            ("work_ticket_id", "DECISION", "当前杆塔区段的工作票ID"),
            ("work_status", "STATUS", "检修计划工作状态"),
            ("review_result", "PERFORMANCE", "人工复核误报/真实结论"),
            ("labor_hours", "VALUE", "人工现场核查消耗工时"),
            ("video_stream_status", "QUALITY", "视频流连通率及质量评分"),
            ("drone_verification_status", "STATUS", "无人机复检确认状态"),
            ("camera_id", "IDENTITY", "监控摄像机ID属性"),
            ("fire_danger_index", "RISK", "森林防火火险指数"),
            ("line_name", "RELATION", "关联输电线路名称")
        ]
        
        for idx, (name, tag, desc) in enumerate(fields_data):
            f = RawField(
                job_id="state-grid-project",
                raw_name=name,
                normalized_name=name,
                description=desc,
                data_type="SRC-01" if name in ["tower_id", "alarm_id", "alarm_time", "alarm_type", "video_stream_status", "camera_id", "line_name"] else ("SRC-02" if name in ["humidity", "wind_speed"] else ("SRC-03" if name in ["work_ticket_id", "work_status"] else ("SRC-04" if name in ["review_result", "labor_hours"] else ("SRC-05" if name == "drone_verification_status" else "未提供")))),
                position_index=idx,
                tags=json.dumps([tag]),
                tag_evidence="Seeded correctly"
            )
            session.add(f)

        # 7. Create BusinessObjects
        objects_data = [
            ("空间与资产层", "tower_id、camera_id、line_name"),
            ("风险事件层", "alarm_id、alarm_time、alarm_type"),
            ("证据与上下文层", "humidity、wind_speed、work_ticket_id、work_status"),
            ("业务操作与闭环层", "review_result、labor_hours、video_stream_status")
        ]
        for name, fields in objects_data:
            obj = BusinessObject(
                project_id="state-grid-project",
                name=name,
                description=fields,
                status="confirmed"
            )
            session.add(obj)

        # 8. Create OpportunityCards
        opps_data = [
            (
                "基于微气象与历史样本核验云雾误报山火",
                "视频监控AI识别算法受能见度、水汽影响，常将云雾误判为山火烟雾，导致大量无效核查。",
                "结合湿度、风速及该点位历史误报率，对低火险天气下的山火告警进行置信度纠偏。",
                "山火烟雾告警误报率 (降低 75%)",
                ["提效", "避险"],
                ["alarm_type", "humidity", "wind_speed", "review_result"],
                ["fire_danger_index"]
            ),
            (
                "基于运检工作票核验计划作业误报外破",
                "吊车等施工机械进入通道进行正常的计划内检修时，被监控算法误报为外力破坏隐患。",
                "自动比对同一杆塔、时段的检修工作票，对匹配的工作计划告警进行白名单自动过滤。",
                "外破告警自动过滤率 (过滤 90%)",
                ["提效"],
                ["alarm_type", "work_ticket_id", "work_status", "tower_id"],
                ["drone_verification_status"]
            ),
            (
                "基于空间校验与无人机补证核验局部机械漏识别",
                "吊车臂架局部被遮挡时，AI算法置信度过低，容易漏报引起外破事故。",
                "对处于施工高发区、周边有许可施工项目的低置信度告警，触发无人机抵近补证拍摄核验。",
                "高风险隐患漏报率 (降低 95%)",
                ["避险"],
                ["alarm_type", "video_stream_status", "drone_verification_status", 'camera_id'],
                ["fire_danger_index"]
            )
        ]
        for title, issue, action, kpi, val_types, fields, gaps in opps_data:
            opp = OpportunityCard(
                project_id="state-grid-project",
                title=title,
                business_issue=issue,
                business_action=action,
                target_kpi=kpi,
                value_types=json.dumps(val_types),
                referenced_fields=json.dumps(fields),
                data_gaps=json.dumps(gaps),
                review_status="confirmed",
                confidence=0.92
            )
            session.add(opp)

        # 9. Create DataGaps
        gaps_data = [
            ("告警时间与类型", "必需", "available", "使用监控系统事件记录"),
            ("微气象环境湿度", "必需", "available", "从微气象监测系统直接接入"),
            ("检修工作票数据", "必需", "available", "从运检系统定时同步"),
            ("森林防火火险指数", "可选", "missing", "需向气象局采购外部气象数据源"),
            ("无人机复检确认状态", "增强", "partial", "需要配置无人机巡检系统接口")
        ]
        for need, importance, status, sugg in gaps_data:
            gap = DataGap(
                project_id="state-grid-project",
                need=need,
                importance=importance,
                status=status,
                suggestion=sugg
            )
            session.add(gap)

        # 10. Create ValuationVariables
        vars_data = [
            ("A 单次业务动作价值", 300.0, 800.0, "CNY/次", "人工现场核查平均成本(含车辆、人工、时效)"),
            ("DELTA_P 判断改善区间", 0.65, 0.78, "比例", "历史误报率和过滤置信度"),
            ("F 年发生频次", 12000.0, 18000.0, "次/年", "月度告警统计数据"),
            ("E 可审计系数", 0.80, 0.90, "比例", "现场闭环核查记录可信度")
        ]
        for var, low, high, unit, src in vars_data:
            val_var = ValuationVariable(
                project_id="state-grid-project",
                variable=var,
                lower=low,
                upper=high,
                unit=unit,
                source=src
            )
            session.add(val_var)

        await session.commit()
        print("Successfully seeded all project entities for 'state-grid-project'!")

if __name__ == "__main__":
    asyncio.run(main())
