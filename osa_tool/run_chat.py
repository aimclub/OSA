import os
import sys
import time

from osa_tool.config.osa_config import OSAConfig
from osa_tool.config.settings import ConfigManager
from osa_tool.core.models.agent_status import AgentStatus
from osa_tool.osa_agent.context import AgentContext
from osa_tool.osa_agent.graph import build_graph
from osa_tool.osa_agent.state import OSAState
from osa_tool.run import initialize_git_platform, prepare_repository_input, resolve_publishing_options
from osa_tool.ui.input_for_chat import InitialChatInput, collect_user_input
from osa_tool.utils.arguments_parser import build_parser_from_yaml
from osa_tool.utils.logger import setup_logging, logger
from osa_tool.utils.utils import osa_project_root, parse_folder_name


def main():
    # Create a command line argument parser
    parser = build_parser_from_yaml(extra_sections=["settings"])
    parser.add_argument("--web-chat", action="store_true", help="Use the JSON-lines web chat protocol.")
    parser.add_argument("--log-dir", help="Directory for OSA log files.")
    parser.add_argument("--upload-dir", help="Private per-session directory for web chat ZIP uploads.")
    args = parser.parse_args()

    if args.web_chat:
        from osa_tool.web_chat import run_web_chat

        return run_web_chat(args)

    # Collecting user parameters
    user_input: InitialChatInput = collect_user_input()

    # Initialize logging
    logs_dir = os.path.join(os.path.dirname(osa_project_root()), "logs")
    repo_name = parse_folder_name(user_input.repository)
    setup_logging(repo_name, logs_dir)

    args.repository = user_input.repository
    prepare_repository_input(args)

    # Initialize infrastructure
    config_manager = ConfigManager(args)
    git_agent, workflow_manager = initialize_git_platform(args, config_manager)

    create_fork, create_pull_request = resolve_publishing_options(args, git_agent)

    agent_config = OSAConfig(
        config_manager=config_manager,
        git_agent=git_agent,
        workflow_manager=workflow_manager,
        create_fork=create_fork,
        create_pull_request=create_pull_request,
        delete_dir=args.delete_dir,
        enable_replanning=True,
        enable_memory=True,
    )
    context = AgentContext(agent_config)

    # Create initial state from user input
    initial_state = OSAState(
        repository=args.repository,
        attachment=user_input.attachment,
        active_request=user_input.user_request,
        active_request_source="user",
        session_id=f"session_{int(time.time())}",
        status=AgentStatus.INIT,
    )

    # Create the graph
    graph = build_graph(context)

    # Execute the graph
    result_state_dict = graph.invoke(initial_state)
    result_state = OSAState.model_validate(result_state_dict)
    logger.debug(f"Result plan:\n{result_state.plan}")


if __name__ == "__main__":
    sys.exit(main())
