#!/usr/bin/env python3
"""
LangGraph多角色智能客服决策系统启动脚本
便捷的开发和生产环境启动工具
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path

def check_dependencies():
    """检查依赖是否已安装"""
    try:
        import fastapi
        import uvicorn
        import langgraph
        import langchain
        import openai
        print("✅ 所有依赖已正确安装")
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_env_file():
    """检查环境变量文件"""
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  未找到 .env 文件")
        print("请复制 .env.example 为 .env 并配置必要的环境变量")
        return False
    
    # 检查关键环境变量
    from dotenv import load_dotenv
    load_dotenv()
    
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key or openai_key == "your-openai-api-key-here":
        print("❌ 请在 .env 文件中配置有效的 OPENAI_API_KEY")
        return False
    
    print("✅ 环境变量配置正确")
    return True

def run_development():
    """启动开发服务器"""
    print("🚀 启动开发服务器...")
    cmd = [
        sys.executable, "-m", "uvicorn",
        "app.main:app",
        "--reload",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--log-level", "info"
    ]
    subprocess.run(cmd)

def run_production():
    """启动生产服务器"""
    print("🚀 启动生产服务器...")
    try:
        import gunicorn
        cmd = [
            "gunicorn",
            "app.main:app",
            "-w", "4",
            "-k", "uvicorn.workers.UvicornWorker",
            "--bind", "0.0.0.0:8000",
            "--log-level", "info"
        ]
        subprocess.run(cmd)
    except ImportError:
        print("❌ 生产模式需要安装 gunicorn")
        print("请运行: pip install gunicorn")
        sys.exit(1)

def run_tests():
    """运行测试"""
    print("🧪 运行测试...")
    cmd = [sys.executable, "-m", "pytest", "-v"]
    subprocess.run(cmd)

def run_lint():
    """运行代码检查"""
    print("🔍 运行代码检查...")
    
    # Black格式化
    print("📝 运行 Black 格式化...")
    subprocess.run([sys.executable, "-m", "black", "app/"])
    
    # isort导入排序
    print("📋 运行 isort 导入排序...")
    subprocess.run([sys.executable, "-m", "isort", "app/"])
    
    # flake8代码检查
    print("🔍 运行 flake8 代码检查...")
    subprocess.run([sys.executable, "-m", "flake8", "app/"])
    
    # mypy类型检查
    print("🔍 运行 mypy 类型检查...")
    subprocess.run([sys.executable, "-m", "mypy", "app/"])

def install_dependencies():
    """安装依赖"""
    print("📦 安装依赖...")
    cmd = [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"]
    subprocess.run(cmd)

def show_system_info():
    """显示系统信息"""
    print("📊 系统信息:")
    print(f"Python版本: {sys.version}")
    print(f"工作目录: {os.getcwd()}")
    print(f"环境变量文件: {'.env 存在' if Path('.env').exists() else '.env 不存在'}")
    
    # 检查关键依赖版本
    try:
        import fastapi
        print(f"FastAPI版本: {fastapi.__version__}")
    except ImportError:
        print("FastAPI: 未安装")
    
    try:
        import uvicorn
        print(f"Uvicorn版本: {uvicorn.__version__}")
    except ImportError:
        print("Uvicorn: 未安装")
    
    try:
        import langgraph
        print(f"LangGraph版本: {langgraph.__version__}")
    except ImportError:
        print("LangGraph: 未安装")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="LangGraph多角色智能客服决策系统启动工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python run.py dev                    # 启动开发服务器
  python run.py prod                   # 启动生产服务器
  python run.py test                   # 运行测试
  python run.py lint                   # 代码检查和格式化
  python run.py install                # 安装依赖
  python run.py info                   # 显示系统信息
        """
    )
    
    parser.add_argument(
        "command",
        choices=["dev", "prod", "test", "lint", "install", "info"],
        help="要执行的命令"
    )
    
    parser.add_argument(
        "--skip-checks",
        action="store_true",
        help="跳过依赖和环境检查"
    )
    
    args = parser.parse_args()
    
    print("🤖 LangGraph多角色智能客服决策系统")
    print("=" * 50)
    
    # 显示系统信息
    if args.command == "info":
        show_system_info()
        return
    
    # 安装依赖
    if args.command == "install":
        install_dependencies()
        return
    
    # 运行代码检查
    if args.command == "lint":
        run_lint()
        return
    
    # 运行测试
    if args.command == "test":
        if not args.skip_checks and not check_dependencies():
            sys.exit(1)
        run_tests()
        return
    
    # 检查依赖和环境（对于dev和prod命令）
    if not args.skip_checks:
        if not check_dependencies():
            print("\n💡 提示: 使用 'python run.py install' 安装依赖")
            sys.exit(1)
        
        if not check_env_file():
            sys.exit(1)
    
    # 启动服务器
    if args.command == "dev":
        run_development()
    elif args.command == "prod":
        run_production()

if __name__ == "__main__":
    main()