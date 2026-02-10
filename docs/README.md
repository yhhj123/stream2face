# stream2face 文档中心

欢迎使用 stream2face 文档。这里包含了从入门到进阶的完整指南。

## 📚 文档目录

### 1. [架构设计文档](ARCHITECTURE.md)
深入了解 stream2face 的技术架构和设计决策。

**内容**:
- 整体架构图
- 视频/音频处理流程
- 核心组件详解
- 线程模型和同步机制
- 性能优化策略
- 扩展性设计

**适合**: 想要深入理解系统设计的开发者

### 2. [API 文档](API.md)
完整的 API 参考手册，包含所有公开接口。

**内容**:
- 配置 API
- 编排器 API
- 换脸模块 API
- 变声模块 API
- 输入/输出模块 API
- 工具类 API

**适合**: 需要编程集成或二次开发的开发者

### 3. [开发指南](DEVELOPMENT.md)
从零开始的开发环境设置和最佳实践。

**内容**:
- 开发环境设置
- 项目结构说明
- 代码规范
- 测试指南
- 调试技巧
- Git 工作流
- 贡献指南

**适合**: 想要参与项目开发的贡献者

### 4. [配置指南](CONFIGURATION.md)
详细的配置说明和使用场景示例。

**内容**:
- 完整配置示例
- 每个配置项详解
- 常见使用场景配置
- 性能调优建议
- 环境变量说明

**适合**: 需要根据实际需求调整配置的用户

### 5. [故障排查指南](TROUBLESHOOTING.md)
常见问题和解决方案。

**内容**:
- 安装问题
- 模型问题
- 运行时错误
- 性能问题
- 换脸/变声质量问题
- 日志分析

**适合**: 遇到问题需要解决方案的所有用户

## 🚀 快速导航

### 我想...

#### 快速开始使用
→ 查看主 [README.md](../readme.md) 的"快速开始"部分

#### 了解如何配置
→ 阅读 [配置指南](CONFIGURATION.md)

#### 解决运行问题
→ 查看 [故障排查指南](TROUBLESHOOTING.md)

#### 二次开发集成
→ 参考 [API 文档](API.md) 和 [开发指南](DEVELOPMENT.md)

#### 理解系统原理
→ 深入 [架构设计文档](ARCHITECTURE.md)

#### 贡献代码
→ 遵循 [开发指南](DEVELOPMENT.md) 的贡献部分

## 📖 阅读顺序建议

### 新用户
1. 主 README.md (快速开始)
2. 配置指南 (了解配置选项)
3. 故障排查 (遇到问题时查阅)

### 开发者
1. 架构设计文档 (理解系统)
2. 开发指南 (设置环境)
3. API 文档 (编程参考)

### 高级用户
1. 配置指南 (性能调优)
2. 架构设计文档 (深入原理)
3. API 文档 (自定义功能)

## 💡 文档约定

### 代码块

**Python 代码**:
```python
from stream2face.config import load_config
config = load_config()
```

**Shell 命令**:
```bash
pip install -r requirements.txt
```

**配置文件**:
```yaml
input:
  type: webcam
  width: 1280
```

### 符号说明

- ✅ 推荐做法
- ❌ 不推荐做法
- ⚠️ 注意事项
- 💡 提示
- 🔧 故障排查

### 平台标记

- 🪟 Windows 特定
- 🐧 Linux 特定
- 🍎 macOS 特定
- 🌐 跨平台通用

## 🔗 相关链接

- **GitHub**: https://github.com/yourusername/stream2face
- **Issues**: https://github.com/yourusername/stream2face/issues
- **Discussions**: https://github.com/yourusername/stream2face/discussions

## 📝 文档贡献

发现文档错误或需要补充？

1. Fork 项目
2. 编辑 `docs/` 下的 Markdown 文件
3. 提交 Pull Request

### 文档写作规范

- 使用清晰简洁的语言
- 提供实际可运行的代码示例
- 包含必要的截图或图表
- 标注适用的平台和版本
- 保持文档与代码同步更新

## 🆘 获取帮助

### 文档中找不到答案？

1. 搜索 [GitHub Issues](https://github.com/yourusername/stream2face/issues)
2. 在 [Discussions](https://github.com/yourusername/stream2face/discussions) 提问
3. 提交新 Issue (使用问题模板)

### 联系方式

- Discord: [链接]
- QQ 群: [群号]
- Email: support@example.com

---

**最后更新**: 2026-02-10
**文档版本**: v0.1.0
**软件版本**: v0.1.0
