"""
Dependency workflow example for Agent Manager.

This example demonstrates:
1. Creating structured dependencies (tasks, checklists, templates)
2. Agents loading and using dependencies
3. Workflow automation with dependencies
"""

import asyncio
from dotenv import load_dotenv

from agent_manager import AgentManager, DependencyManager, PostgresManager, Config

load_dotenv()


async def main():
    """Main example function."""
    print("=" * 60)
    print("Agent Manager - Dependency Workflow Example")
    print("=" * 60)

    # Initialize
    config = Config()
    db_manager = PostgresManager(config.database)
    await db_manager.initialize()

    agent_manager = AgentManager(db_manager)
    dependency_manager = DependencyManager(db_manager)

    try:
        # 1. Create various types of dependencies
        print("\n1. Creating dependencies...")

        # Task dependency
        task_id = await dependency_manager.create(
            name="code-review-task",
            type="task",
            content="""# Code Review Task

## Objective
Review the submitted code for quality, security, and best practices.

## Steps
1. Check code style and formatting
2. Review for security vulnerabilities
3. Assess performance implications
4. Verify documentation
5. Test coverage analysis

## Deliverable
Detailed review report with actionable items.
""",
            org="workflow-demo",
        )
        print(f"✓ Created task: {task_id}")

        # Checklist dependency
        checklist_id = await dependency_manager.create(
            name="deployment-checklist",
            type="checklist",
            content="""# Deployment Checklist

- [ ] Run all tests
- [ ] Update version number
- [ ] Build production artifacts
- [ ] Review security scan results
- [ ] Update documentation
- [ ] Create release notes
- [ ] Deploy to staging
- [ ] Run smoke tests
- [ ] Deploy to production
- [ ] Monitor metrics
""",
            org="workflow-demo",
        )
        print(f"✓ Created checklist: {checklist_id}")

        # Template dependency
        template_id = await dependency_manager.create(
            name="bug-report-template",
            type="template",
            content="""# Bug Report Template

## Description
[Provide a clear description of the bug]

## Steps to Reproduce
1. [First step]
2. [Second step]
3. [...]

## Expected Behavior
[What should happen]

## Actual Behavior
[What actually happens]

## Environment
- OS: [e.g., Windows 11]
- Version: [e.g., 1.0.0]
- Browser: [if applicable]

## Additional Context
[Any other relevant information]
""",
            org="workflow-demo",
        )
        print(f"✓ Created template: {template_id}")

        # Workflow dependency (YAML)
        workflow_id = await dependency_manager.create(
            name="ci-cd-workflow",
            type="workflow",
            content="""# CI/CD Workflow

workflow:
  name: "Build and Deploy"
  
  triggers:
    - push:
        branches: [main]
    - pull_request:
        branches: [main]
  
  jobs:
    - build:
        steps:
          - checkout
          - install_dependencies
          - run_tests
          - build_artifacts
    
    - deploy:
        needs: [build]
        steps:
          - deploy_to_staging
          - run_smoke_tests
          - deploy_to_production
""",
            org="workflow-demo",
        )
        print(f"✓ Created workflow: {workflow_id}")

        # 2. Create an agent with dependency access
        print("\n2. Creating agent with dependency access...")
        agent_id = await agent_manager.create(
            name="workflow-assistant",
            system_prompt="""You are a workflow assistant. You have access to various 
dependencies including tasks, checklists, templates, and workflows. 
Use the load_dependency tool to access them when needed.""",
            provider="openai",
            model_name="gpt-4",
            org="workflow-demo",
            tools=["load_dependency"],
            settings={"temperature": 0.7},
            api_key_env_var="OPENAI_API_KEY",
        )
        print(f"✓ Created agent: {agent_id}")

        # 3. List dependencies by type
        print("\n3. Listing dependencies by type:")
        for dep_type in ["task", "checklist", "template", "workflow"]:
            deps = await dependency_manager.list(org="workflow-demo", type=dep_type)
            print(f"   {dep_type}: {len(deps)} item(s)")

        # 4. Demonstrate agent using dependencies
        print("\n4. Example agent interactions:")
        print("   (Agent can load dependencies using the load_dependency tool)")
        print("\n   Example prompts:")
        print('   - "Load the code-review-task and explain the steps"')
        print('   - "Show me the deployment-checklist"')
        print('   - "Load the bug-report-template"')
        print('   - "Explain the ci-cd-workflow"')

        # 5. Clean up
        print("\n5. Cleaning up...")
        await agent_manager.delete(agent_id)
        await dependency_manager.delete(task_id)
        await dependency_manager.delete(checklist_id)
        await dependency_manager.delete(template_id)
        await dependency_manager.delete(workflow_id)
        print("✓ Cleanup complete")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise

    finally:
        await db_manager.close()
        print("\n✓ Database connection closed")

    print("\n" + "=" * 60)
    print("Dependency workflow example completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
