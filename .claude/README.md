# Gemini 代码审查系统

使用 Google Gemini AI 自动审查代码质量并验证工作是否符合要求。

## 🌟 功能特性

### 代码质量检查
- ✅ 代码风格和可读性
- ✅ 潜在的 bug 和逻辑错误
- ✅ 性能问题
- ✅ 安全漏洞（SQL注入、XSS、命令注入等）
- ✅ 最佳实践遵循
- ✅ 代码重复和冗余
- ✅ 错误处理
- ✅ 注释和文档完整性

### 工作验证检查
- ✅ 是否完成了所有需求
- ✅ 是否有遗漏的功能
- ✅ 测试覆盖是否充分
- ✅ 文档是否更新
- ✅ 代码是否符合项目规范

## 📦 组件说明

```
.claude/
├── setting.json          # 配置文件
├── gemini_reviewer.py    # 主审查脚本
├── review.sh            # 手动审查工具
├── reviews/             # 审查报告目录
└── README.md            # 本文档

.git/hooks/
└── pre-commit           # Git 提交前自动触发审查
```

## 🚀 快速开始

### 1. 配置 API Key

获取 Gemini API Key: https://aistudio.google.com/app/apikey

设置环境变量：

```bash
export GEMINI_API_KEY='your-api-key-here'
```

为了持久化，可以添加到你的 shell 配置文件：

```bash
# ~/.bashrc 或 ~/.zshrc
echo 'export GEMINI_API_KEY="your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

### 2. 安装依赖

```bash
pip3 install requests
```

### 3. 测试审查系统

手动审查当前暂存的文件：

```bash
.claude/review.sh
```

审查特定文件：

```bash
.claude/review.sh file1.py file2.js
```

## 🔧 使用方法

### 自动审查（推荐）

当你执行 `git commit` 时，pre-commit hook 会自动触发 Gemini 审查：

```bash
git add .
git commit -m "Add new feature"
# 🤖 自动触发 Gemini 审查
```

如果审查发现严重问题，提交会被阻止：

```
❌ 发现 2 个严重问题，已阻止提交！
请修复这些问题后再次提交。
```

### 手动审查

不提交代码，只进行审查：

```bash
# 审查所有暂存的文件
.claude/review.sh

# 审查指定文件
.claude/review.sh src/main.py src/utils.js
```

### 跳过审查（不推荐）

如果紧急情况需要跳过审查：

```bash
git commit --no-verify -m "Emergency fix"
```

## ⚙️ 配置选项

编辑 `.claude/setting.json` 来自定义审查行为：

```json
{
  "gemini_review": {
    "enabled": true,                    // 是否启用审查
    "api_key_env": "GEMINI_API_KEY",   // API Key 环境变量名
    "model": "gemini-2.0-flash-exp",   // 使用的模型
    "severity_threshold": "medium",     // 严重性阈值
    "auto_block_on_critical": true,     // 发现严重问题时自动阻止提交
    "generate_report": true,            // 是否生成详细报告
    "report_path": ".claude/reviews/"   // 报告保存路径
  }
}
```

### 可用模型

- `gemini-2.0-flash-exp` - 最新快速模型（推荐）
- `gemini-1.5-pro` - 高性能模型
- `gemini-1.5-flash` - 快速模型

### 严重性级别

- `CRITICAL` - 严重问题（安全漏洞、数据丢失风险等）
- `HIGH` - 重要问题（明显的 bug、性能问题）
- `MEDIUM` - 中等问题（代码质量、最佳实践）
- `LOW` - 轻微问题（风格、优化建议）
- `INFO` - 信息提示

## 📊 审查报告

每次审查都会生成详细报告，保存在 `.claude/reviews/` 目录：

```
.claude/reviews/
├── review_20260104_143022.md
├── review_20260104_151530.md
└── review_20260104_162145.md
```

报告包含：
- 审查时间
- 审查的文件列表
- 发现的问题及严重性
- 代码优点
- 改进建议
- 整体评价

## 🎯 最佳实践

1. **提交前审查**: 养成每次提交前审查代码的习惯
2. **小批量提交**: 每次提交较少的文件，审查更快更准确
3. **重视严重问题**: CRITICAL 和 HIGH 级别的问题必须修复
4. **定期查看报告**: 分析历史报告，改进代码质量
5. **调整配置**: 根据项目需求调整审查标准

## 🛠️ 故障排除

### API Key 未设置

```
❌ 错误: 未找到 GEMINI_API_KEY 环境变量
```

**解决方案**: 设置环境变量 `export GEMINI_API_KEY='your-key'`

### API 调用失败

```
API 调用失败: Connection timeout
```

**可能原因**:
- 网络连接问题
- API Key 无效
- 达到配额限制

**解决方案**:
- 检查网络连接
- 验证 API Key 是否正确
- 查看 [Gemini API 配额](https://ai.google.dev/pricing)

### Hook 未执行

**解决方案**:
```bash
chmod +x .git/hooks/pre-commit
chmod +x .claude/review.sh
```

## 📝 禁用/启用审查

### 临时禁用

```bash
git commit --no-verify -m "message"
```

### 永久禁用

编辑 `.claude/setting.json`:

```json
{
  "gemini_review": {
    "enabled": false
  }
}
```

### 重新启用

设置 `"enabled": true` 即可。

## 🔗 相关链接

- [Gemini API 文档](https://ai.google.dev/docs)
- [获取 API Key](https://aistudio.google.com/app/apikey)
- [API 定价](https://ai.google.dev/pricing)

## 💡 提示

- Gemini API 有免费配额，适合个人和小团队使用
- 审查大文件时可能需要更长时间
- 建议配合 CI/CD 系统使用，实现完整的代码质量保障

## 📄 许可证

本工具遵循项目主许可证。

---

**享受 AI 辅助的代码审查体验！** 🚀
