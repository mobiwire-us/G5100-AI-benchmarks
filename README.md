# G5100 AI Benchmarks

MobiWire Genio AI 静态站点与 benchmark 数据仓库。

网站地址：<https://mobiwire-us.github.io/G5100-AI-benchmarks/>

## 目录结构

```text
G5100-AI-benchmarks/
├── .github/workflows/deploy.yml   # GitHub Pages 构建与发布工作流
├── Website/                       # 前端网站源码（Vue 3 + Vite）
├── Rawdata/                       # benchmark 原始日志与测试数据
└── Docs/                          # 相关文档
```

`Rawdata/` 和 `Docs/` 中的 `.gitkeep` 仅用于占位，可替换为实际文件。

## 本地开发

需要 Node.js 20 或更高版本。

```bash
cd Website
npm ci
npm run dev
```

开发服务器默认运行在 <http://localhost:5173>。

构建生产版本：

```bash
cd Website
npm ci
npm run build
```

构建产物输出到 `Website/dist`。该目录已被 `.gitignore` 忽略，不需要提交到仓库。

## 部署

推送到 `main` 分支会触发 `.github/workflows/deploy.yml`：

1. 在 `Website/` 目录执行 `npm ci` 和 `npm run build`
2. 将 `Website/dist` 上传为 GitHub Pages artifact
3. 发布到 <https://mobiwire-us.github.io/G5100-AI-benchmarks/>

由于 Vite 配置了相对资源路径（`base: './'`），站点在仓库子路径下可直接访问，无需修改 Pages 访问地址。
