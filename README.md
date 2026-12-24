# zk-automation-skills

工业自动化 AI Agent 技能合集与西门子 PLC / HMI 工程编程规范（脱敏开源版）。  
覆盖 **Siemens TIA Portal V16~V21 (Openness)**、**威纶通 Weintek (EasyBuilder Pro)**、**昆仑通态 MCGS (McgsStu / McgsPro)**、**西门子 WinCC / Smart** 以及 **工业 HMI 通用 UI 设计**。

## 目录结构

| 目录 | 说明 | 包含数量 |
|---|---|---:|
| [`00_PLC与HMI编程标准`](./00_PLC与HMI编程标准) | 西门子 PLC（S7-1200/G2/1500）与 HMI 编程规范（案例版 v1.2）、架构与工作规则、`AGENTS.md` | 3 份规范 |
| [`01_博途_TIA_Portal_V16-V21`](./01_博途_TIA_Portal_V16-V21) | `plc-skill` + 全套 TIA Portal V16~V21 Openness（块、硬件、变量表、全局库、安全、驱动、Simatic SD、Add-In 等） | 33 个 Skill |
| [`02_威纶通_Weintek`](./02_威纶通_Weintek) | `weintek-hmi-engineering`（EasyBuilder Pro `.emtp` 工程生成、S7-477 端口参数规范与自动化脚本） | 1 个 Skill |
| [`03_昆仑通态_MCGS`](./03_昆仑通态_MCGS) | `mcgs-engineering-skill`（McgsStu MCS 与 McgsPro MCP 离线/在线组态） | 1 个 Skill |
| [`04_西门子_WinCC`](./04_西门子_WinCC) | `wincc-smart-offline-engineering-skill`（WinCC / Smart 离线工程处理） | 1 个 Skill |
| [`05_HMI通用UI设计`](./05_HMI通用UI设计) | `HMI-UI-Design-Skill`（工业监控画面视觉与交互排版参考） | 1 个 Skill |

## 核心工程规范亮点（v1.2）

- **西门子 TIA Portal PLC**：
  - 统一内置四大无加密标准块组（`程序块FA` / `程序块FB` / `程序块FC` / `程序块FC_M` 共 41 块）；
  - `FC1` 按实际 DI 模块硬件槽位分段直读（STL/SCL），其余控制与通讯统一使用 LAD；
  - 通讯轮询读写闭环、HMI ↔ DCS `DCS_Last` 无扰动跟踪切换、受保护块边界声明。
- **威纶通 EasyBuilder Pro HMI（S7-1200/G2/1500 `driver_id=477`）**：
  - 修复 `driver_id=477` 端口 `ip_dwords` / `com_port_no` 导致 `Device No Response` 的实测约束；
  - 全工程统一 `#E6E6FA` 底色、透明镂空线框、直立体报警条、主画面 1px 数据边框与多层矢量圆灯；
  - 操作画面 8 行满排与全行 3D `连锁/解除 + 启动 + 停止` 按钮、趋势曲线一页双图且按单位严格分图。

## 脱敏与免责说明

- 本仓库已移除所有本机绝对路径、客户真实项目名称及 `.emtp` / `.ap21` 商业工程二进制文件；
- 使用 `02_威纶通_Weintek` 自动化脚本前，请自行将您的基础母版放入 `02_威纶通_Weintek/weintek-hmi-engineering/templates/zk_base_template.emtp`；
- 严禁未经授权直接将离线生成程序下载至运行中的工业现场设备，所有工程须经离线仿真与现场安全验收。

## License

[MIT](./LICENSE)
