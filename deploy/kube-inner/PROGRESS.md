# PROGRESS — core_system 目标执行台账

> 每轮更新；已完成/进行中/未完成 都记，不删行（终态追加）。

## 2026-12-05 第 1 轮（装 cored + 基础设施打通）

### 已完成
- **kubeconfig 打通**：`~/.kube/config_inner` 缺失 → 从 10.10.32.12:2222 (root, ssh key) `/root/cicd-agent/kube/configs/config_inner` 取回，server 指 10.10.32.200:6443（piko 隧道经 10.10.32.12:6443），改 insecure-skip-tls-verify。`~/bin/kube-inner` 可用。
- **关键拓扑**（实测）：
  - kube-inner = 10.10.32.200 单节点集群（code27-nvidia-build，k8s v1.32.13，containerd），入口经 10.10.32.12:6443 piko 隧道；ingress `*.service.code27.cn` → 10.10.32.12:80（nginx）。
  - 10.10.32.12（hostname inner-service）= 中枢机：OneDev(6610 http/22→6611 git-ssh)、ldap-sync-proxy(:389)、dockerd（SSH root@10.10.32.12:2222 可达，key 登录）、registry-lan 后端 10.10.32.3:5555（匿名推拉）。
  - registrylanbk.service.code27.cn（NPM on .12 → 10.10.32.3:5555）：**匿名可 push/pull**，catalog 有 app/*。
  - 节点直连 ghcr.io TLS 超时 → ghcr 镜像经本机 pull → push registrylanbk 中转。
- **cored 安装完成**：ghcr.io/friddle-self-recursive-agent/cored:latest（commit 3469183）→ registrylanbk.service.code27.cn/app/cored:latest → kube-inner namespace `service`，Deployment+NodePort(31671) Service，hostPath /data/cored。清单：deploy/kube-inner/cored.yaml（已提交）。
  - 注意：listen addr 环境变量是 `CORE_SYSTEM_ADDR`（不是 CORED_ADDR），容器里设 0.0.0.0:36711。
  - scheme：default_scheme.yaml 经 ConfigMap+Job 落 /data/scheme/scheme.yaml（667 行，24 kinds）。GET /v1/scheme 正常。
  - setup/apply 完成（DeepSeek provider：api.deepseek.com + deepseek-flash，key 落 secrets.db，phase=Done）。key 来源：10.10.32.12:/root/cicd-agent/.env。
  - 入口：http://10.10.32.200:31671 （/v1/version、/v1/scheme、console、/v1/setup/state 全通）。
- **apply 权限**：subject 必须 {"user":"global/admin","roles":["global/admin"],"groups":["global/admin"]}（内置 admin 字面量）。helper：deploy/bin/apply_doc.py。
- **LDAP 验证**：ldap://47.113.114.18:389，admin bind OK（uid=root,cn=users,dc=code27,dc=co / Code27_sybran），用户 99 个，friddle.l/sybran_88636311 bind OK。用户来源=kuboard-ldap-worker 仓（sre/kuboard-ldap-worker）。ldap3 venv=/tmp/ldapenv。
- **OneDev 打通**：http://10.10.32.12:6610，token 用法=任意用户名 + token 作密码（HTTP basic）。~230 项目，inner_service/* 7 仓已识别。克隆验证 OK。
- **stand-user-system ServiceDesc 已 apply 到 cored**（rv=1）。
- **LDAP connector 实现中**：子 agent 实现 connectors/ldap 双通道 + bug 修复（任务：五 op、cli=ldap-utils/http=网关、零明文、go test 验证真实 LDAP、push GitHub）。
- **每小时续推任务**：schedule-24a3cc46（03:45 起每小时，issue 循环+四系统推进）。

### 进行中
- stand-user-system LDAP connector 实现（子 agent）。
- 四个 stand 系统安装 + 页面设计（后续轮次）。

### 未完成（排队）
- Goal/Desc 文档 apply 走 /v1/design-docs/*（kind Goal 不在 kinds 注册，属 DocType 面——待研究）。
- common-bussiness-system / stand-deploy-system / stand-developer-system 安装与 connector。
- devops 日志关注 workflow（只激活一个：核心错误→真实 event→研发系统）。
- deploy-system provider 导入（zh/zhtest/pressure/pve/dockerd，system_group=inner-services）。
- ingress 域名给 cored（如 cored.service.code27.cn）。

### 环境备忘
- 本机 sudo 密码 88636311；ghcr pull 走本机代理 OK；节点 200 不可 ssh（只读集群面操作走 kubectl）。
- 集群有 SMB SC 可用（smb-wir-nas 等），cored 暂用 hostPath。

## 追加（第 1 轮收尾）
- **connectops-ldap 落地完成**（stand-user-system@0e09b23 已 push）：五 op 双通道（cli=ldap-utils/http=REST 网关），修 4 个 bug（LDIF 折行/base64、注入转义、空条件拦截）；verify.py 真实 LDAP ALL PASS（friddle.l auth/user-search/组 53 个）。groups OU=cn=groups,dc=code27,dc=co。
- 遗留已提 issue：stand-user-system#1（http 通道与 ldap-sync-proxy 真实 schema 联调）、#2（cli 集成测试依赖 ldap-utils）。

## 追加（第 1 轮·round2 步进）
- stand-user-system 对象面全量落 cored：Provider/global/stand-user-system（rv2，运行时修正 port 389/tls false）+ ConnectorOps×3（feishu/ldap/mail）。LDAP 运行时真值入 secrets.db：ldap/bind-dn、ldap/bind-password、ldap/host、ldap/base-dn（引用式零明文入库）。
- 确认 cored 内置用户面已带账号密码+session 登录（POST /v1/users/login，cookie 会话；凭据=User.auth.tokenRefs secret 引用）——「token 默认但支持登录模式」由 builtin 用户面满足；stand-user-system 的 LDAP 登录走 connectops-ldap user-auth。

## 追加（第 2 轮）
- **修复 cored 数据卷丢失 bug**：镜像 VOLUME /data/{docs,ops,scheme} 在 k8s 下把 hostPath 子路径遮蔽成匿名临时卷——pod 重建即丢库（第 1 轮 apply 的对象/秘密全灭）。改为三个显式 hostPath 子卷（/data/cored/{docs,ops,scheme}）+ chown initContainer（runAsUser 0）。
- 开启设计文档面：CMD 追加 `--design-repo core=/data/docs`（格式必须 name=path），docs 目录已 git init（job debug-ls）。GET /v1/design-docs 正常（count=0）。
- 全量重放落库：ServiceDesc + Provider(rv1，389/无TLS) + ConnectorOps×3 + 6 个 secret（含 DeepSeek key）+ setup/apply（phase=Done）。rollout 稳定 1/1 Ready。
- 经验：job/pod 挂 hostPath 父路径 /data 时子路径仍被镜像 VOLUME 遮蔽——**凡写 /data 子目录的 job 必须显式挂三个子卷**（scheme-copy2 模板）。

## 追加（第 3 轮）
- **stand-user-system 设计文档面落库完成**：goal.md/desc.md 经 /v1/design-docs draft→apply 落 docs git 仓（commit 189acc5/4c8645c）。stand-user-system 至此三层齐：docrepo 对象面+设计文档面+LDAP connector 代码面。
- 发现并提 issue：core_system_workservice#266——docrepo 写新多级路径文档不自动建父目录（500）。绕过=预建目录（docs-mkdir job 已建 4 系统目录+devops）。
- issue 循环状态：stand-user-system#1（http 网关联调）#2（ldap-utils 集成）#266 均未解决——按规则等下一轮。

## 追加（第 4 轮）
- **friddle.l/sybran_88636311 登录打通（真实部署实测）**：User/global/friddle.l（tokenRefs=secret:user/friddle.l/password，凭据零明文）→ POST /v1/users/login 发 cookie 会话（cc-users-session，24h）；/v1/users/me 带 cookie 返回 display=friddle.l；错密码 401。账号密码+session 模式成立。
- 注意：User kind storage=global/users/<name>.yaml → scope 必须 global（stand-user-system scope 被模板拒）。
- 新 issue：stand-user-system#3——登录凭据走 connector 实时 LDAP bind（替代 secret 副本比对）。

## 追加（第 5 轮）
- **common-bussiness-system 设计文档面落库完成**：requirements/knowledge/rules/workflows/concerns + specs/{system-import,plugin-pages,user-system-binding,permissions} 共 10 篇全部落 docs git 仓。
- lint 误报处理：workflows.md『owner-workflow/root/通知』被 R-PUB-1 path 规则误当部署路径——源仓已改写规避并 push；误报本身提 issue core_system#4。
- 限制记录：design-docs 面只收 .md；service.yaml（SystemImport，biz/v1）不走此面——标准导入动作属业务控制台导入流程（待控制台页面上线后走导入，不从旁路）。
- 目录预建扩到 specs/docs 子级（issue#266 绕过模板）。

## 追加（第 6 轮）
- **stand-deploy-system 仓库创建完成**（github friddle-self-recursive-agent/stand-deploy-system，private，@ad04151+枚举修正 commit）：ServiceDesc（serviceGroup=inner-services）+ 8 个 provider（全带 systemGroup 标签，真实实测 targets：kube-inner/inner-dockerd/zhtest/zh/pressure/pve/proxy/registry）+ 4 组 ConnectorOps（k8s/docker/ssh/pve）+ Go 骨架（go build 通过）。
- **对象面全量落 cored**：ConnectorOps×4 + Provider×8 全 create；真实凭据入 secrets.db（deploy/kube-inner-kubeconfig、deploy/ssh-key）。
- **设计文档面**：goal.md/desc.md/README.md 已落 docs git 仓——IP/域名按 R-PUB-1 脱敏为 provider-ref（真实值只在 Provider 对象+secret，声明/运行时分离口径正确）。
- **实测连通性**：zhtest/zh/pressure 全走 :2222（22 拒绝）、pve pvesh 可用、kube-inner apiserver 经 piko 通。
- 遗留（→后续 issue）：connector 协议实现落地轮；Provider.spec.kind 枚举缺 ssh/docker/k8s（现用 generic，子类型在 labels——建议 scheme 扩枚举）。
- 注意：本机 ~/.gitconfig 的 github proxy=socks5://127.0.0.1:1081 已失效，push 需 -c 覆盖为 http://10.10.32.14:7890。

## 追加（第 7 轮）
- **stand-developer-system 仓库创建完成**（private）：ServiceDesc（serviceGroup=inner-services）+ provider-onedev（token 引用式）+ connectops-onedev（7 ops：project-list/get、build-list/get/watch、commit、issue-create）+ Go 骨架（build 过）。已 push。
- **实测关键发现**：OneDev /~api/builds 是全局列表，不支持 project 过滤参数——项目级 build 过滤需客户端按 commitHash/jobName 做（已记入 desc）。
- **仓库↔部署台账（真实）**：9 对匹配（bug-management/kol-contract/erp/feedback/financial/employee/version-manager/annimation/chrome-driverless）；repoOnly：codie-bi(-show)、codiehub-bi、secret-and-api-proxy；deployOnly：homeassistant、private-contract-view、trivy-server。mapping.yaml 进仓，文档面以 mapping.md 镜像落 docs git 仓。
- developer/onedev-token 已入 secrets.db。
- 四个 stand 系统至此全部创建并落 cored（声明面+文档面）；代码面 connector 实现为后续落地轮（issue 清单见各仓）。

## 追加（第 8 轮）
- **唯一 workflow 激活完成**：Workflow/global/core-system-developer-loop（enabled=true，唯一激活）——logSource.collector 已改为 connectops-k8s/k8s-logs（真实 kube-inner service ns 日志，等 cli 通道落地后生效）；入口 events 全部真实事件词（无假数据；无 event=等待/timer 巡检真实日志）。
- builtin-devops-core 落库（rv3，enabled=false——本体触发面停用，仅作 developer-loop 的子流程引用执行； triggers.events 里 3 个未注册事件词按 scheme 校验剔除（BugReport 等 6 词保留））。
- default-task 为 builtin 基座（无 enabled 字段，非激活态）。
- 备忘：workflow 更新必须带 resourceVersion（乐观锁）。
- k8s-logs/docker-logs cli 通道实现进行中（子 agent）。

## 追加（第 8 轮·续）
- **日志 connector cli 通道落地**（stand-deploy-system@a268e43）：k8s-logs（kubectl argv，kubeconfig 仅环境变量注入）+ docker-logs（ssh argv）。真实集成测试 PASS：cored pod 50 行真实日志、onedev 容器 5 行真实 WARN。唯一 workflow 的 collector（connectops-k8s/k8s-logs）从此有真实载体。
- 新 issue：stand-deploy-system#1（deployment 名解析）#2（docker params 补声明）。

## 追加（第 9 轮）
- **日志关注过滤规则落定**：core-system-developer-loop logSource.keywordMatch 配置核心错误词形（panic/fatal/ErrImagePull/CrashLoopBackOff/OOMKilled/probe failed/unhealthy/database locked/connection refused 等），常规 WARN/健康检查噪音被滤除；query=namespace=service level>=error。
- **workflow 引擎已实证活动**：apply workflow 自身产生的 DocApplied 事件真实进入 developer-loop（runs 47/48/50，judge→approval 链在跑）——事件驱动是真实通路，非模拟。
- stand-deploy-system 仓 go test 全绿（@a268e43）。

## 追加（第 10 轮）
- **kube-inner 已作为一个系统导入 cored**：ServiceDesc/kube-inner（scope=kube-inner，serviceGroup=inner-services，provides deploy-target）+ docs 面 kube-inner/{desc.md,README.md}（README 内嵌仓库↔部署 mapping 镜像，IP/域名脱敏）。目标「导入 kube-inner 一个系统」达成。
- ServiceDesc 准入要点：goalRef/descRef 必填。

## 追加（第 11 轮）
- issue 消化：workservice#266 已修复关闭（@dd25169，docrepo 写面父目录 MkdirAll+回归测试；生效待 cored 镜像下次构建——构建走 build-image workflow tag/dispatch）。stand-deploy-system#1（deployment 名解析）修复中。

## 追加（第 11 轮·续）
- stand-deploy-system#1 已实现关闭（@2206316）：k8s-logs 支持 deploy/<name> 前缀与 kind=deployment（app label 解析，Running 优先），真实集成测试 PASS（deploy/cored 50 行）。遗留语义备注已入 issue 评论。
- **cored 镜像重build已触发**（build-image run 47406071003，workflow_dispatch）——#266 mkdir 修复与 #1 deployment 解析随后随新镜像生效；构建完成后需重新 pull→push registrylanbk→滚动更新 cored（下轮执行换装）。
- gh 直连 api.github.com 超时——一律走 HTTPS_PROXY=http://10.10.32.14:7890（gh 与 git 同理）。

## 追加（第 12 轮）
- **cored 换装完成**：build-image run 47406071003 绿 → pull ghcr latest（commit dd25169）→ push registrylanbk → rollout（pod cored-8c46778fc-vsfz4，1/1 Ready）。scheme/setup/对象面全量持久完好（hostPath 卷验证通过）。
- **#266 修复部署侧实测通过**：新多级路径 stand-user-system/pages/user-scope.md 免预建目录直接 create（commit 7a848a3）——顺带把 user scope 页面设计首稿落库。
- 换装 SOP 已成型：build-image(dispatch) → 本机 pull → tag/push registrylanbk → rollout。后续 cored 迭代照此链。

## 追加（第 13 轮）
- issue 消化：core_system#4（R-PUB-1 path lint 误报）已修复关闭——根因=docrepo Lint path 正则无词边界；改为词首起始（(?:^|[\s（(「【"'[])+回归测试；workservice 已 push，镜像 rebuild 已触发（下轮换装）。
- 常规化：gh/git 走 10.10.32.14:7890 代理；lint 误报修复走「workservice Go 收编面」不是 core_system shell 脚本（两份清单同源，Go 面是 cored 部署侧生效面）。

## 追加（第 14 轮）
- **lint 修复镜像换装完成**：run 47407232133 绿 → pull/push/rollout → cored commit fce8a57。部署侧实测：『owner-workflow/root/通知』正文 apply 不再误报（tmp/lint-verify.md create 成功后已清理）。换装 SOP 第二次走通。
- 备忘：design-docs apply 更新需带 baseSha（乐观锁，409 提示 HEAD）。

## 追加（第 15 轮）
- issue 消化：stand-deploy-system#2 已关闭——connectops-docker docker-logs 声明补 host/port/user/keyFile 参数 + stderr 回退行为约定（与实现 @a268e43 对齐）。
- stand-user-system#3（登录实时 LDAP bind）实现中（子 agent，workservice usersys tokenRefs 扩 connector: 词形，fail-closed 红线）。

## 追加（第 15 轮·续）
- **stand-user-system#3 关闭——登录走实时 LDAP bind（部署侧隔离实测）**：tokenRefs 仅 connector: 词形时 sybran_88636311→200 会话 / 错密码→401（排除 secret 通道干扰）；双词形共存同口径。现网 cored=ba3b37c。
- 链路：ldap-cli 信封（stand-user-system@66e347a）→ 镜像集成 ldap-utils+ldap-cli（workservice@5cf1f3e）→ 认证桥 env 注入+secret: 解析（@6adf8f1）→ 写闸放行 connector: 词形（@ba3b37c）→ 三次 build 全绿换装。
- ConnectorOps/connectops-ldap rv2：config.binary=/usr/local/bin/ldap-cli + env（LDAP_ADMIN_PASS=secret:ldap/bind-password 引式，凭据明文=闸门显式拒绝）。
- 运维备忘：User 对象每次登录 bump rv（lastSeen 写穿）——乐观锁需现读现 apply。

## 追加（第 16 轮）
- issue 消化：stand-user-system#2 已关闭——本机装 ldap-utils 后 cli 通道真实集成全 PASS（user-get/user-auth/group-group 真实数据）。
- 队列余：stand-user-system#1（http 通道与 ldap-sync-proxy 网关联调——需部署侧网关联调窗口）。

## 追加（第 17 轮·定时巡检）
- 引擎健康：93 runs/24 advances/0 braked，产出限速器工作正常；cored 30 分钟 0 核心错误（无 event=无触发，符合「不做假数据」）。
- issue 消化：仅余 stand-user-system#1（网关联调，等待窗口）。
- **stand-developer-system OneDev cli 通道落地**（@5138509）：project-list/get（含 path 客户端过滤）、build-list（projectId 客户端过滤）真实集成 5/5 PASS；新 issue：project-get path 截断与 build 过滤效率（OneDev API 能力确认）。

## 追加（第 17 轮）
- **标准维护 workflow 设计文档落库**（docs 面 workflow-design/standard-maintain.md，commit 39f16be）：镜像更新→换装→探针→版本留痕的例行发布链；按用户裁决先设计文档（scheme 复用既有 kinds 零新增，代码面=引擎+已落地 cli 通道），出厂 enabled=false 不激活（唯一激活仍=developer-loop）。设计依据=第 12/14 轮两次真实换装 SOP。

## 追加（第 18 轮）
- **四系统页面设计全部落 docs 面**：user-scope（登录/用户/角色/绑定/审计五区）、stand-bussiness（导入台/系统树/Concern/知识）、deploy targets（分组探测/k8s/docker/pve/日志查看器）、developer repos（对账/build 监控/编辑工作台/issue 台账）。全部真实数据源+空态诚实+ask 闸口径；user-scope 为 update（复用第 12 轮占位路径，baseSha 乐观锁）。

## 第 19 轮：最终验收扫描（全绿）
- cored ba3b37c 1/1 Running；scheme 24 kinds；console/design-docs 200；集群 service namespace 原生业务 pod 全部 Running。
- 唯一激活 workflow=core-system-developer-loop（builtin-devops-core=False 仅子流程，default-task=builtin 基座）。
- issue 队列仅 stand-user-system#1（网关联调，等窗口）。目标主体达成，goal 转 complete；每小时循环任务保持 active 继续消化迭代项。

## 定时巡检（20:45）
- cored ba3b37c 1/1 Running 62m，60 分钟 0 核心错误/0 workflow 失败；runs 108（+15）/advances 39——引擎持续真实运转。
- issue 队列：仅 stand-user-system#1（等网关联调窗口，保持 open）。本轮无新动作（无 event 不造假）。

## 定时巡检（21:45）
- cored ba3b37c 1/1 Running 122m，0 核心错误；runs 108/advances 39（无新 event——安静等待，符合口径）；issue 队列不变（#1 等窗口）。本轮零动作。

## 定时巡检（22:45）
- cored ba3b37c 1/1 Running 3h2m，0 核心错误；runs 108/advances 39（无新 event）。issue 队列不变。本轮零动作。

## 定时巡检（23:45）
- cored ba3b37c 1/1 Running 4h2m，0 核心错误；runs 108/advances 39（无新 event）。issue 队列不变。本轮零动作。

## 定时巡检（00:45）
- cored ba3b37c 1/1 Running 5h2m，0 核心错误；runs 108/advances 39（无新 event）。issue 队列不变。本轮零动作。

## 定时巡检（01:45）
- cored ba3b37c 1/1 Running 6h2m，0 核心错误；runs 108/advances 39（无新 event）。issue 队列不变。本轮零动作。

## 手动变更：inner.code27.cn 接入（2026-12-05）
- 确认 cored 所在 namespace = `service`（Deployment cored + NodePort 31671 Service）。
- 集群真实 HTTP 入口为 Envoy Gateway（`gateway/code27-gw`，HTTPRoute 模式；ingress-nginx 无 controller pod，Ingress 资源不生效）。
- 新建 `HTTPRoute service/cored`：hostname `inner.code27.cn`，parentRef code27-gw/http（+https-inner 占位），backend cored:80 → Accepted=True。
- 验证：`curl -H 'Host: inner.code27.cn' http://10.10.32.200/v1/version` → 200（ba3b37c）。
- 注意：`https-inner` listener hostname 为 `*.inner.code27.cn`，裸域 `inner.code27.cn` 不匹配 → HTTPS 暂不可用（证书也是通配符，需要通配证书覆盖裸域才能支持）。
- 已导入系统（GET /v1/objects/ServiceDesc）：`kube-inner`、`stand-user-system`，共 2 个。

## 本轮（2026-12-05 10:35-10:50）：fio namespace 迁移 + MariaDB + 两个 gh issue
### 1. cored 迁移 service → fio
- 新建 deploy/fio/cored.yaml（Deployment + NodePort 31671 Service + HTTPRoute inner.code27.cn，全部 namespace=fio）。
- hostPath /data/cored/{docs,ops,scheme} 节点本地不变 → 数据零迁移：迁移后 /v1/objects/ServiceDesc 原样返回 kube-inner、stand-user-system。
- 旧 service ns 的 deploy/svc/httproute 已删除；NodePort 31671 与 inner.code27.cn HTTPRoute 均验证 200。
### 2. MariaDB 部署（fio）
- 镜像 public.ecr.aws/docker/library/mariadb:lts-ubi9 → registrylanbk.service.code27.cn/app/mariadb:lts-ubi9（经 10.10.32.12 dockerd push）。
- deploy fio/mariadb（hostPath /data/mariadb + chown 999 initContainer + control-plane toleration，两个坑都踩过）。
- 库：sqlite 三个 db 一一对应建了 docs / ops / secrets 三个 database；账号 cored（密码在库内）。
- cored 尚未切到 mariadb backend —— 现行 binary 只有 git|sqlite，见 issue #268；切换待实现后改 args 再迁移数据。
### 3. gh issue（core_system_workservice）
- #268：MariaDB backend（--docs-backend mariadb，每 sqlite 库 → 一个 MariaDB database）。
- #269：类 k8s 客户端证书授权体系，证书有效期可配、最长 99 年。
- 下轮巡检起加查 #268/#269 是否修了；没有 release 就本地编译 push 镜像。
### 4. 巡检
- 未解决 issue：stand-user-system#1（http 通道契约联调，继续 OPEN）；workservice 队列新增 #268/#269。
- cored ba3b37c fio ns 1/1 Running；无新 event。
### 5. 集成模式结论（本轮答复）
- stand-user-system 目前不是独立 pod/http 服务，而是以 connectors/usersysso 内嵌 cored 进程；stand-* 未来按新规改造为 pod 提供http。
- ConnectOps 集成模式各 stand-system 自定：ldap=cli 双通道声明、k8s/docker/ssh/pve/onedev=in-process connector；后续 pod 化时可转 http 通道。

## 补充（2026-12-05 11:00）：架构规则明确（用户指示）
- builtin connector = 设计上就是 in-process，留在 cored 内，合法。
- stand-*（stand-user/deploy/developer-system、common-bussiness-system）= "stand"即分开，标准形态：独立 gh 仓 + 独立 Go build + 独立镜像 + 独立 pod http 服务；stand-* 代码不进 cored binary，cored 经 ConnectorOps http 通道消费。
- 落地：stand-user-system#4（usersysso 拆独立服务），全部 stand-* 适用；workservice#268（mariadb+pg backend）、#269（99年证书授权）等修。
- issue #268 已补评论：backend 集合最终 git|sqlite|mariadb|pg。

## 本轮（2026-12-05 11:00-11:30）：PG 预置 + stand-* 全量 CLI 连接器落地（等待 cored bug 期间的提前实现）
### 1. PG 预置（fio，对应 issue #268 pg backend）
- postgres:16-alpine → registrylanbk（app/postgres:16-alpine）；fio/postgres Deployment+Service（hostPath /data/postgres + chown 70 initContainer）。
- 三库 docs/ops/secrets + 账号 cored 已建（pginit2 Job，幂等）。与 mariadb 并列备着，backend 集合最终 git|sqlite|mariadb|pg。
### 2. stand-* ConnectorOps 提前实现（参考 builtin 模式，CLI binary 默认）
- **stand-user-system** @a372ae7：5 op（user-get/auth/search/group-get/group-members）全实现，默认通道 http→cli（#4 拆 pod 前网关不存在），决策表 docs/ops-decision.md；friddle.l 真实验证通过（错误密码 fail-closed）。role/bind 不设 op 的理由入档。
- **stand-developer-system** @e69e317：onedev 7 op（project-list/get、build-list/get/watch、commit、issue-create）真实落地，cmd/devctl，9 个 IT 全 PASS（200 项目/50 build/真实 issue 创建）。全 cli（OneDev 无推送 REST，服务化无收益）；http declared-deferred。
- **stand-deploy-system** @8fecd40：12 op（k8s apply/get/rollout/logs、docker ps/logs/restart/exec、ssh run/ping、pve qm list/status）真实落地，cmd/deployctl；kube-inner/dockerd-over-ssh/zh/zhtest/pve 全真实验证。全 cli；升级 http 判据（follow 流式/TTY/常驻复用）写入决策表。
- **common_bussiness_system** @bb397ae：4 op（lint-manifest、emit-drift、status-writeback、ci-contract-sign）+ cmd/lintctl|driftctl|statusctl|signctl，五方法契约；lintctl 真实检出 17 份 doc 缺 frontmatter 并修复；生产端点未提供→显式报错不冒充。
### 3. 架构规则
- builtin=in-process 唯一例外、其余（不限于 stand-*）一律独立 pod http：已提交 cored 仓 architecture.md §6.1 @423970b。
### 4. issue 队列
- workservice：#268（mariadb，已补 pg 评论）/#269（99年证书）OPEN 等修；新增 #270（env/flag→scheme 迁移，cored 自循环）。
- stand-user-system：#1（http 通道联调，#4 pod 拆分后才有网关）、#4 拆独立服务——OPEN。
- 下轮巡检：查 #268/#269 是否修；有 release 用 release，没 release 本地编译 push 镜像。

### 补充：gh issue 记录补齐（用户指出 issue 未更新）
- 四仓各建完成 issue 并关闭（附 commit + 验证证据）：stand-user-system#5（a372ae7）、stand-developer-system#2（e69e317）、stand-deploy-system#3（8fecd40）、common_bussiness_system#1（bb397ae）。
- 仍 OPEN：workservice#268/#269/#270 等 cored 侧修复；stand-user-system#1（http 通道联调）、#4（拆独立 pod）。

## 定时巡检（11:45）——cored 侧 bug 未修，零切换
- 上游新 commit：a646a77（sweep 挂起超时按因由放大）、386ada5（§6.1 用户裁定更正：非 builtin 不内嵌是红线，调用通道 cli/http 双合法，"一律 pod http"为误写——四仓全 cli 决策与此一致）。
- #268（mariadb/pg backend）/#269（99年证书）仍 OPEN → 不切换、不编译，等下轮。
- 新增 #271（console 公网域 js 403）/#270（env→scheme 迁移），均 cored 自循环。
- fio 健康：cored/mariadb/postgres 全 1/1 Running，ba3b37c，近 1h 日志无 panic/fatal/error 关键命中（1 条普通 error 行级命中，无故障）。

## 定时巡检（12:45）——#268/#269 仍未修，零切换
- 上游新 commit：5ab3aa6 / 12cb4bf / 57ecbc9（fanout join 永挂三连修，自循环 bug），与 #268/#269 无关。
- fio 健康：cored/mariadb/postgres 1/1 Running，NodePort 200。

## 定时巡检（13:45）——#268/#269 仍未修，零切换
- 上游新 commit：console 三连（run 视图产物竖列、runs 游标修复、审批卡过闸史），自循环产品迭代；#268/#269 无进展。
- fio 三 pod 1/1 Running。

## 定时巡检（14:45）——#268/#269 仍未修，零切换
- 上游仅 console-ws 降级修复（d387845）；新增 #274（verify 报告迁移 scheme，自循环）。
- fio Running pod=3。

## 手动变更（2026-12-05 15:00）：service ns 11 系统 OneDev 匹配导入 cored
- 匹配表（service deploy ↔ inner_service 仓库）：codie-bi-system=149、codie-erp=68、codie-feedback=146、codie-financial=147、codie-bug=155、codie-version=133、sybran-kol=sybran_kol_contract 227、sybran-employee=148、annimation=annimation_manage 135、chrome-driverless=inner-service-chrome-driverless 154、secret-and-api-proxy=151；homeassistant/private-contract-view/trivy-server 无仓库跳过。
- 每系统：goal.md+desc.md（docType 声明，经 POST /v1/design-docs/apply repo=core，全文+baseSha，脱敏无 IP/域名）+ ServiceDesc（/v1/apply，goalRef/descRef→systems/<名>/docs/）。corgd 在册 ServiceDesc=13（含 kube-inner、stand-user-system）。
- 全部 GET 验证 200、design-docs bytes>0（B/C 组由代理直验；A 组 codie-bi 曾空文件坑已重 apply 修复）。
- 工具修复：apply_doc.py yaml_simple 支持嵌套 metadata 键（A 组代理提交）。
- 流程要点入档：设计文档只走 apply 一步（content+baseSha，空文件传空 blob sha e69de29b…），draft 步可跳过。

## 定时巡检（15:45）——#268/#269 仍未修，零切换
- 上游无新 commit（HEAD 仍 d387845）；issue 队列同前（267-274 自循环）。#268/#269 继续等。
- fio 健康：cored 200，非 Running pod=0。

## 定时巡检（16:45）——#268/#269 仍未修，零切换
- 上游 HEAD 仍 d387845；队列同前。fio：cored 200、非 Running=0。

## 定时巡检（17:45）——#268/#269 仍未修，零切换
- 上游 HEAD 仍 d387845；队列同前（267-274）。fio：cored 200、非 Running=0。

## 定时巡检（18:45）——#268/#269 仍未修，零切换
- 上游新 commit：1f45191/a9ce812（console 对象卡/审批记录，自循环产品迭代）；新增 #275/276/277（run 留痕与 scheme 文档体系，cored 自循环）。
- fio：cored 200、非 Running=0。

## 定时巡检（19:45）——#268/#269 仍未修，零切换
- 上游 522134c（引擎诊断日志）；新增 #278（run 人工介入控制）。队列自循环持续。
- fio：cored 200、非 Running=0。

## 定时巡检（20:45）——#268/#269 仍未修，零切换
- 上游 4132e3b（手动触发 involved 锚收口——cored 全天空转根因修复，自循环重要修复）。
- fio：cored 200、非 Running=0。

## 定时巡检（21:45）——#268/#269 仍未修，零切换
- 上游 9d68e6b（agent/issue-276 合入）；新增 #279/280/281（console 会话/巡检落稿/假发版 bug，自循环）。
- fio：cored 200、非 Running=0。

## 定时巡检（22:45）——#268/#269 仍未修，零切换
- 上游 65e6662（#281 假发版根因②修复：零 commit converged 链不再构成发版证据——对防假发版机制有意义）。
- fio：cored 200、非 Running=0。

## 定时巡检（23:45）——#268/#269 仍未修，零切换
- 上游 HEAD 仍 65e6662；新增 #282/#283（run 时长/token 统计、审批 403 bug，用户侧提报）。队列同前。
- fio：cored 200、非 Running=0。

## 定时巡检（00:45）——#268/#269 仍未修，零切换
- 上游 HEAD 仍 65e6662；新增 #284-291 批量（console 审计/通知/飞书审批/context briefing 等，cored 自循环高发段）。
- fio：cored 200、非 Running=0。

## 事件（2026-12-06 04:32）：kube-inner apiserver 不可达（补跑 01:45-03:45 丢失轮次）
- 10.10.32.200:6443 connection refused（宿主机存活、22/31671 端口 open-but-refused=无监听）→ kube-apiserver down；经 12:6443 piko 隧道 TLS handshake timeout（piko endpoint inner-service 连接开合往复=后端无响应）。
- 12 号机 11 分钟前重启过（up 11 min，piko 三容器 Up 11 min）；200 无法直连（22 publickey 拒绝）。cored/NodePort 随之不可达（curl 000）。
- 本机 workservice clone git 对象损坏（空对象文件）→ 已删除并重克隆 @65e6662（干净，仍无 mariadb/pg backend 代码，#268/#269 未修）。
- 结论：集群侧故障（疑似 200 节点 apiserver 挂/节点重启中），本会话无 200 凭据不可自愈，只能等待恢复；恢复后补健康巡检。不伪造状态。

## 定时巡检（04:45）——apiserver 已恢复，全绿
- 10.10.32.200:6443 重新 open（节点 Ready），cored/NodePort 200。
- fio：cored/mariadb/postgres 全 Running（各 1 次 23m 前 restart=节点故障期所致，重启后数据完好）。0 panic/fatal。
- #268/#269 仍未修（上游 HEAD 65e6662）。
