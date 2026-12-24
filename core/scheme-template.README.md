# 公共 Scheme 模板

[scheme.yaml](scheme.yaml)提供可公开的基础类型和声明。运行时可以扩展字段与类型。模板保留通用默认值和引用占位，实例连接、凭据和主机路径属于独立配置。

[出厂声明](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml)由程序加载。会话策略另由 [Register](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) 注册。对照时先比较公共字段和共同契约，再核对[初始化对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md)。检查对象值时要使用同一 scope 和名称。
