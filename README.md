# rrderived：Shadowrocket 定向分流

2026-11-29：生成配置和个人模块均已将 Google、YouTube、现有 AI 服务改为固定 RackNerd 出口。节点访问凭据不属于此仓库。

## iPhone / Mac 使用

1. 保留已经扫码导入、验证出口正确的 Reality 节点，将其名称准确设为 `RackNerd-SanJose`。
2. 在该节点的 `ⓘ → 代理通过` 中选择良心云香港04并保存。首页选中的是 RackNerd，香港04是它的前置。
3. 备份小火箭当前配置后，导入 `published/shadowrocket-custom.conf`，选择“使用配置”，全局路由保持“配置 / Config”。
4. 进入代理分组检查 `RackNerd-Exit`：应只出现 `RackNerd-SanJose`。若为空，先修正节点名称，不能将其他节点随意填入该组。
5. 通过小火箭日志确认 Google、YouTube、OpenAI/Claude/Gemini 等命中 `RackNerd-Exit`，并复核节点“代理通过”仍为香港04。Config 模式下，普通IP查询网站可能命中其他规则，不能单凭它判断定向分流失败；临时切到“代理”并选RackNerd可单独验证节点出口，随后恢复Config。

独立模块用户使用 `modules/personal.module`，对应组为 `Personal-RackNerd`，AI与Muse组只引用它。完整conf用户不需要再叠加该模块；已有旧模块时先备份并核对规则优先级，避免旧Oracle规则覆盖新策略。

## 更新边界

- `RackNerd-Exit` / `Personal-RackNerd` 按完整名称匹配导入节点，没有配置机场直接出口、Oracle或DIRECT作为后备。节点缺失/不可用时应处理故障，不自行添加改变最终出口的回退。
- 香港04的“代理通过”是设备节点设置，公共conf不能替你携带机场/VPS凭据。每台设备分别设置；订阅更新后复核。小火箭版本支持时可启用“保持代理通过”。
- 若要求前置丢失时拒绝连接，可在当前小火箭版本核实 `close-if-proxy-chain-missing` 选项后启用；此开关影响所有代理链，本次未全局添加。
- 保留现有全局DNS设置。域名交给代理端解析与配置全局DNS-over-PROXY是两件事；本次未把全设备DNS强制切到RackNerd，也未复制HomeProxy的TCP DNS配置。客户端解析策略和IP规则可能触发本地查询，需在设备DNS日志验证。
- YouTube规则优先于广义Google规则；AI包含OpenAI、Claude、Gemini及显式Muse/Meta API、Antigravity等域名。新增Google/YouTube集合使用blackmatrix7公开Shadowrocket规则，规则集更新仍受上游内容影响。
- X、Microsoft、Apple、国内直连及默认HK策略维持本项目原行为。旧Oracle/日新辅助组保留以兼容既有引用，但上述定向规则不再使用它们。
- Claude在此前VPS测试中仍返回403；固定出口不是账号/服务可用性的保证。

## 生成与验证

```powershell
python scripts/build_shadowrocket_config.py upstream.conf published/shadowrocket-custom.conf
python -m unittest discover -s tests -v
```

日更工作流继续从Johnshall源配置生成。本次只替换既有发布文件的本地补丁块，避免同时引入上游大规模变化；测试验证发布产物能由当前构建器重复生成。

`scripts/build_shadowrocket_config.py`负责完整conf；`modules/personal.module`是独立模块，两者仍是不同输出路径，跨文件一致性由测试约束。

本地修改不会自动发布到GitHub。只有提交并推送源代码与发布文件后，原远程配置URL及日更任务才会采用本次策略。远程地址仍为：

`https://raw.githubusercontent.com/road2/rrderived/main/published/shadowrocket-custom.conf`

回退：设备恢复备份的旧配置；仓库可从基线提交 `04ca30a1dc161fd61278ebb31f6878af81e7a48a` 取回旧生成器、模块与发布文件。不要仅回退产物而保留新生成器，否则下次日更会重新应用新策略。
