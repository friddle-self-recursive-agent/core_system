---
title: gh-issue 代码协议（OpsProtocol）
digest: interface gh-issue/v1 的字面契约——cli/api 双通道词形映射、回执规范化、错误码
docType: OpsProtocol
metadata:
  interface: "Interface/builtin/connector/gh-issue"
  appliesTo: Interface
tags:
  - {tag: opsprotocol, tag_type: doc}
  - {tag: gh, tag_type: domain}
---
# gh-issue 代码协议

## channels

| 通道 | invocation | 词形映射 | 鉴权 |
|---|---|---|---|
| cli | cli | `gh issue list/get/comment`（connectops-gh CLI 通道封装；GH_TOKEN 环境注入） | token |
| api | api | GitHub REST v3：`GET /repos/{owner}/{repo}/issues`、`GET …/issues/{n}`、`POST …/issues/{n}/comments` | Bearer token |

## protocol

- 回执规范化（全通道一致）：`{number:int, title:string, state:open|closed, body:string, url:string, labels:[string], author:string, updatedAt:RFC3339}`——展示面只消费本词形（R-ENG-11 解耦口径）。
- issue-list：`state ∈ open|closed|all（缺省 open）`；`limit` 上限 100；回执=上述词形数组（按 updatedAt 降序）。
- issue-comment：幂等=false（重复调用产生重复评论）——调用方凭 dedupKey 自律。
- 错误码：`404 repo/issue 不存在`、`401 token 缺失/失效`、`403 权限不足`、`422 词形非法`——错误一律 `{error: string}` 信封，诚实缺席不编造。

## acceptance

- connectops-gh 声明 implements 本接口后，四 op 全部机械对账（Lint R1）；console issue 展示走 issue-display。
