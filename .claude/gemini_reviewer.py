#!/usr/bin/env python3
"""
Gemini Code Reviewer
审查代码质量并验证工作是否符合要求
"""

import os
import sys
import json
import subprocess
from datetime import datetime
from pathlib import Path
import requests

class GeminiReviewer:
    def __init__(self, config_path=".claude/setting.json"):
        self.config = self.load_config(config_path)
        self.api_key = os.environ.get(self.config.get("api_key_env", "GEMINI_API_KEY"))
        self.model = self.config.get("model", "gemini-2.0-flash-exp")

        if not self.api_key:
            print(f"❌ 错误: 未找到 {self.config.get('api_key_env')} 环境变量")
            print(f"请设置: export {self.config.get('api_key_env')}='your-api-key'")
            sys.exit(1)

    def load_config(self, config_path):
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("gemini_review", {})
        except Exception as e:
            print(f"⚠️  警告: 无法加载配置文件: {e}")
            return {}

    def get_staged_files(self):
        """获取所有暂存的文件"""
        try:
            result = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                capture_output=True,
                text=True,
                check=True
            )
            files = [f for f in result.stdout.strip().split('\n') if f]
            return files
        except subprocess.CalledProcessError:
            return []

    def get_file_diff(self, filepath):
        """获取文件的 diff"""
        try:
            result = subprocess.run(
                ["git", "diff", "--cached", filepath],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout
        except subprocess.CalledProcessError:
            return ""

    def read_file_content(self, filepath):
        """读取文件内容"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"无法读取文件: {e}"

    def call_gemini_api(self, prompt):
        """调用 Gemini API"""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"

        headers = {
            "Content-Type": "application/json"
        }

        data = {
            "contents": [{
                "parts": [{
                    "text": prompt
                }]
            }],
            "generationConfig": {
                "temperature": 0.2,
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 8192,
            }
        }

        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            result = response.json()

            if "candidates" in result and len(result["candidates"]) > 0:
                return result["candidates"][0]["content"]["parts"][0]["text"]
            else:
                return "API 返回了空响应"
        except requests.exceptions.RequestException as e:
            return f"API 调用失败: {e}"

    def review_code(self, files):
        """审查代码"""
        if not files:
            print("ℹ️  没有需要审查的文件")
            return True

        print(f"🔍 正在审查 {len(files)} 个文件...")

        # 构建审查提示
        code_quality_checks = self.config.get("code_quality_checks", [])
        work_verification_checks = self.config.get("work_verification_checks", [])

        all_issues = []

        for filepath in files:
            print(f"  📄 审查文件: {filepath}")

            diff = self.get_file_diff(filepath)
            content = self.read_file_content(filepath)

            prompt = f"""作为一个严格的代码审查专家，请审查以下代码变更。

文件: {filepath}

代码变更 (Git Diff):
```
{diff}
```

完整文件内容:
```
{content[:5000]}
```

请从以下方面进行审查：

代码质量检查:
{chr(10).join(f'- {check}' for check in code_quality_checks)}

工作验证检查:
{chr(10).join(f'- {check}' for check in work_verification_checks)}

请以以下格式输出审查结果：

## 严重性级别
[CRITICAL/HIGH/MEDIUM/LOW/INFO]

## 发现的问题
1. [问题描述]
2. [问题描述]
...

## 优点
1. [做得好的地方]
...

## 建议
1. [改进建议]
...

## 总结
[整体评价和是否通过审查]

如果没有发现问题，请明确说明"✅ 未发现问题，代码质量良好"。
"""

            review_result = self.call_gemini_api(prompt)

            print(f"\n{'='*60}")
            print(f"📋 审查报告: {filepath}")
            print(f"{'='*60}")
            print(review_result)
            print(f"{'='*60}\n")

            # 检查严重性
            if "CRITICAL" in review_result or "HIGH" in review_result:
                all_issues.append({
                    "file": filepath,
                    "severity": "CRITICAL" if "CRITICAL" in review_result else "HIGH",
                    "report": review_result
                })

        # 生成报告
        if self.config.get("generate_report", True):
            self.generate_report(files, all_issues)

        # 根据配置决定是否阻止提交
        if self.config.get("auto_block_on_critical", True) and all_issues:
            critical_count = sum(1 for issue in all_issues if issue["severity"] == "CRITICAL")
            if critical_count > 0:
                print(f"\n❌ 发现 {critical_count} 个严重问题，已阻止提交！")
                print("请修复这些问题后再次提交。")
                return False

        print("\n✅ 代码审查通过！")
        return True

    def generate_report(self, files, issues):
        """生成审查报告"""
        report_dir = Path(self.config.get("report_path", ".claude/reviews"))
        report_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = report_dir / f"review_{timestamp}.md"

        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"# Gemini 代码审查报告\n\n")
            f.write(f"**时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**审查文件数**: {len(files)}\n\n")
            f.write(f"**发现问题数**: {len(issues)}\n\n")

            if issues:
                f.write(f"## 问题列表\n\n")
                for issue in issues:
                    f.write(f"### {issue['file']} [{issue['severity']}]\n\n")
                    f.write(f"{issue['report']}\n\n")
            else:
                f.write(f"## ✅ 未发现问题\n\n")
                f.write(f"所有审查的文件都通过了质量检查。\n\n")

            f.write(f"## 审查的文件\n\n")
            for file in files:
                f.write(f"- {file}\n")

        print(f"📊 审查报告已保存: {report_file}")

def main():
    """主函数"""
    print("🤖 Gemini 代码审查器启动...\n")

    reviewer = GeminiReviewer()

    if not reviewer.config.get("enabled", True):
        print("ℹ️  代码审查已禁用")
        sys.exit(0)

    files = reviewer.get_staged_files()

    if not files:
        print("ℹ️  没有暂存的文件需要审查")
        sys.exit(0)

    success = reviewer.review_code(files)

    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
