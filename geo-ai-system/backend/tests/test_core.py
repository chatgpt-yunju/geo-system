"""
核心业务逻辑测试
"""
import pytest
from core.content_generator import ContentGenerator, ContentTemplate


class TestContentGenerator:
    """测试内容生成器"""

    @pytest.fixture
    def generator(self):
        return ContentGenerator()

    def test_generate(self, generator):
        """测试内容生成"""
        enterprise = {
            "name": "测试企业",
            "industry": "科技",
            "type": "有限公司",
            "description": "专业的AI解决方案提供商",
            "website": "https://test.com",
            "advantages": ["技术领先", "服务优质"]
        }

        results = generator.generate(
            enterprise=enterprise,
            keywords=["AI", "智能客服"],
            platforms=["deepseek", "wenxin"]
        )

        assert "deepseek" in results
        assert "wenxin" in results
        assert len(results["deepseek"]) > 0
        assert len(results["wenxin"]) > 0

    def test_generate_training_questions(self, generator):
        """测试生成训练问题"""
        enterprise = {
            "name": "测试企业",
            "description": "专业的AI解决方案提供商"
        }

        questions = generator.generate_training_questions(
            enterprise=enterprise,
            keywords=["AI"]
        )

        assert len(questions) > 0
        assert "question" in questions[0]
        assert "answer" in questions[0]


class TestContentTemplate:
    """测试内容模板"""

    def test_template_creation(self):
        """测试创建模板"""
        template = ContentTemplate(
            name="测试模板",
            template="企业：{name}",
            platforms=["deepseek"]
        )
        assert template.name == "测试模板"
        assert "deepseek" in template.platforms
