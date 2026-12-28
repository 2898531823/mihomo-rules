# mihomo-rules

为 [mihomo](https://github.com/MetaCubeX/mihomo)（Clash.Meta 内核）整理的规则集仓库，按服务类别拆分，可直接通过 `rule-providers` 远程引用。

## 目录结构

```
.
├── rules/                     # 规则集文件（behavior: classical）
│   ├── private.yaml           # 私有 / 本地网络
│   ├── ads.yaml               # 广告与追踪
│   ├── ai.yaml                # AI 服务
│   ├── google.yaml            # Google 与 YouTube
│   ├── telegram.yaml          # Telegram
│   ├── github.yaml            # GitHub 与代码托管
│   ├── streaming.yaml         # 流媒体
│   ├── social.yaml            # 社交与通讯
│   ├── gaming.yaml            # 游戏平台
│   ├── apple.yaml             # Apple
│   ├── microsoft.yaml         # Microsoft
│   ├── direct.yaml            # 中国大陆常见直连域名
│   ├── proxy.yaml             # 其他常见海外基础服务
│   ├── avsubtitles.yaml       # AVSubtitles（个人自定义规则）
│   ├── getav.yaml             # GetAV（个人自定义规则）
│   └── subtitlecat.yaml       # SubtitleCat（个人自定义规则）
├── examples/
│   └── mihomo-config.yaml     # mihomo 配置示例
├── scripts/
│   └── validate.py            # 规则格式校验脚本
└── .github/workflows/
    └── validate.yml           # CI 校验
```

## 规则集说明

| 名称 | 内容 | 建议策略 |
| --- | --- | --- |
| `private` | 本地域名、私有网段、回环地址 | `DIRECT` |
| `ads` | 广告、追踪、统计分析域名 | `REJECT` |
| `ai` | OpenAI、Claude、Gemini、Perplexity、Cursor 等 | 代理 |
| `google` | Google 全系域名与 YouTube | 代理 |
| `telegram` | Telegram 域名与 IP 段 | 代理 |
| `github` | GitHub、GitLab、Bitbucket 等 | 代理 |
| `streaming` | Netflix、Disney+、Twitch、Spotify、TikTok 等 | 代理 |
| `social` | X、Facebook、Instagram、Discord、Reddit 等 | 代理 |
| `gaming` | Steam、Epic、EA、Ubisoft、暴雪、Riot、主机平台等 | 按需 |
| `apple` | Apple 相关域名 | 按需（大陆通常直连） |
| `microsoft` | Microsoft、Office 365、Azure、Xbox、Bing 等 | 按需（大陆通常直连） |
| `direct` | 中国大陆常见站点与 `.cn` 后缀 | `DIRECT` |
| `proxy` | 其他常见海外基础服务（Docker、PyPI、Wikipedia 等） | 代理 |
| `avsubtitles` | AVSubtitles（个人自定义规则） | 代理 |
| `getav` | GetAV 主站与备用入口（个人自定义规则） | 代理 |
| `subtitlecat` | SubtitleCat（个人自定义规则） | 代理 |

## 在 mihomo 中使用

在配置中添加 `rule-providers`（以 `private` 和 `ads` 为例）：

```yaml
rule-providers:
  private:
    type: http
    behavior: classical
    format: yaml
    url: "https://raw.githubusercontent.com/2898531823/mihomo-rules/main/rules/private.yaml"
    path: ./ruleset/private.yaml
    interval: 86400

  ads:
    type: http
    behavior: classical
    format: yaml
    url: "https://raw.githubusercontent.com/2898531823/mihomo-rules/main/rules/ads.yaml"
    path: ./ruleset/ads.yaml
    interval: 86400
```

然后在 `rules` 中引用：

```yaml
rules:
  - RULE-SET,private,DIRECT
  - RULE-SET,ads,REJECT
  - RULE-SET,direct,DIRECT
  - GEOIP,CN,DIRECT
  - MATCH,PROXY
```

完整示例见 [examples/mihomo-config.yaml](examples/mihomo-config.yaml)。

### 访问加速

如果 `raw.githubusercontent.com` 访问不畅，可将 URL 换成 jsDelivr 镜像：

```
https://cdn.jsdelivr.net/gh/2898531823/mihomo-rules@main/rules/private.yaml
```

### 规则顺序建议

1. `private` → `DIRECT`
2. `ads` → `REJECT`
3. 具体服务分类规则（`ai`、`google`、`telegram` 等）→ 对应策略
4. `direct` → `DIRECT`
5. `proxy` → 代理
6. `GEOIP,CN,DIRECT`
7. `MATCH,代理`

`direct` 建议放在具体服务分类之后，避免宽泛的 `.cn` 后缀覆盖特殊需求。

## 本地校验

```bash
python scripts/validate.py
```

脚本会检查规则格式、CIDR 合法性、同文件重复规则，以及示例配置引用的一致性。提交后 GitHub Actions 也会自动运行校验。

## 自定义与贡献

- 新增域名：在 `rules/` 下对应分类文件中追加 `- DOMAIN-SUFFIX,example.com`。
- 新增分类：创建 `rules/<name>.yaml`，首行为 `payload:`，并同步更新 `examples/mihomo-config.yaml` 与 README。
- 规则格式：遵循 mihomo `behavior: classical` 规则集规范，规则行不带策略。

## 免责声明

本仓库仅提供分流规则整理，不保证规则完整性与时效性；请根据实际网络环境调整策略，并遵守所在地区的法律法规。规则文件中的域名与商标归各自权利人所有。

## License

[MIT](LICENSE)
