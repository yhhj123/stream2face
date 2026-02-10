"""下载 RVC 测试模型的辅助脚本。

由于版权和授权原因，本脚本不会自动下载模型。
相反，它会指导你从合法来源获取模型。
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from stream2face.utils.model_manager import MODELS_DIR, list_rvc_models


def check_existing_models():
    """检查已有的 RVC 模型。"""
    rvc_dir = MODELS_DIR / "rvc"
    rvc_dir.mkdir(parents=True, exist_ok=True)

    models = list_rvc_models()

    print("=" * 60)
    print("RVC 模型状态检查")
    print("=" * 60)
    print(f"\n模型目录: {rvc_dir}\n")

    if models:
        print(f"✓ 找到 {len(models)} 个模型:")
        for model in models:
            pth_file = rvc_dir / f"{model}.pth"
            index_file = rvc_dir / f"{model}.index"

            pth_size = pth_file.stat().st_size / (1024 * 1024) if pth_file.exists() else 0
            has_index = "✓" if index_file.exists() else "✗"

            print(f"  • {model}")
            print(f"    - .pth: {pth_size:.1f} MB")
            print(f"    - .index: {has_index}")
    else:
        print("✗ 未找到 RVC 模型")
        print("\n请按照以下步骤获取模型：\n")
        print_download_instructions()


def print_download_instructions():
    """打印下载说明。"""
    print("【方法 1】从社区下载预训练模型 (推荐)")
    print("-" * 60)
    print("1. HuggingFace (最推荐):")
    print("   https://huggingface.co/models?search=rvc")
    print("   - RVC 官方: https://huggingface.co/lj1995/VoiceConversionWebUI")
    print("   - 搜索适合的模型，下载 .pth 和 .index 文件")
    print()
    print("2. GitHub Releases:")
    print("   https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI")
    print("   - 查看 Releases 或 Issues 中的模型分享")
    print()
    print("3. Weights.gg:")
    print("   https://weights.gg/")
    print("   - 搜索 'RVC' 或 'voice conversion'")
    print()
    print("4. 百度网盘/阿里云盘:")
    print("   - 搜索 'RVC 模型下载' 或 '语音转换模型'")
    print("   - B站、知乎等平台有分享链接")
    print()

    print("\n【方法 2】训练自己的模型")
    print("-" * 60)
    print("1. 克隆 RVC WebUI:")
    print("   git clone https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI.git")
    print()
    print("2. 按照官方文档训练模型")
    print("   https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI/wiki")
    print()

    print("\n【安装步骤】")
    print("-" * 60)
    print(f"1. 将下载的 .pth 和 .index 文件放到:")
    print(f"   {MODELS_DIR / 'rvc'}")
    print()
    print("2. 确保文件名匹配 (除扩展名外):")
    print("   voice_model.pth")
    print("   voice_model.index")
    print()
    print("3. 重新运行本脚本验证:")
    print("   python scripts/download_rvc_model.py")
    print()

    print("详细说明请查看: docs/RVC_MODELS.md")


def main():
    """主函数。"""
    print("\n" + "=" * 60)
    print("stream2face - RVC 模型下载助手")
    print("=" * 60 + "\n")

    # 检查现有模型
    check_existing_models()

    print("\n" + "=" * 60)
    print("提示:")
    print("- 模型文件通常为 50-200 MB")
    print("- 建议同时下载 .pth 和 .index 文件以获得最佳质量")
    print("- 首次使用建议下载一个通用测试模型")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
