# Ref · 怎样不用在每份流程里写地址

Ref 把“需要什么资源”交给知道该资源位置的系统解析。声明中写清解析方、资源类型和参数，执行时取得实际位置。这样，仓库入口变化只需要调整负责解析的配置，消费方仍可以指向同一个逻辑对象。

## 落地示范 · 通过项目名取得代码地址

以当前 CodeRefs 为例，调用方请求 `Ref/global/release-source`。该对象的 spec 可以按下列方式描述项目。

```yaml
resolve:
  system: developer-system
  type: code
  params:
    providerRef: Provider/global/source
    project: demo/release
```

1. 解析器读取全局 Ref，再读取所指向的全局 Provider。该路径支持 developer-system 或 stand-developer-system 的 code 类型。
2. 核对 Provider 的连接器与项目路径，优先使用 webBaseUrl，缺省再看 baseUrl。若基址是 `https://code.example.org`，结果为 `https://code.example.org/demo/release`。
3. 如果项目只有一段、连接器不匹配或提供了不受支持的跨域引用，该路径会失败。要固定构建输入还须记录提交或制品摘要。

## 系统对照与职责边界

类似名称解析服务把稳定名称解析成当前地址。这里还要根据类型选择解析器，并由提供方检查参数。定位成功无法说明调用者已经取得仓库访问权。

直接的 `Kind/scope/name` 引用定位声明对象。[Provider](provider.md) 给出能力配置，[外部引用缓存](RefExternalCache.md) 保存可阅读内容，[Revision](revision.md) 说明当时使用的版本。

[Ref 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L405-L414) · [解析器接口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/refresolve/ref.go) · [代码引用实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/refresolve/code.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Ref.md) · [概念索引](README.md)
