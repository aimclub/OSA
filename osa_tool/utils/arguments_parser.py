import argparse
import os
import sys
from typing import Any

import tomli
import yaml

from osa_tool.utils.utils import build_arguments_path, build_config_path


def build_parser_from_yaml(extra_sections: list[str] | None = None) -> argparse.ArgumentParser:
    """
    Build an ArgumentParser based on a YAML configuration file.

    Args:
        extra_sections (list[str] | None): Optional list of section names from YAML
            to include (used for specialized pipelines).

    Returns:
        argparse.ArgumentParser: Configured argument parser.
    """

    config_yaml = read_arguments_file(build_arguments_path())
    config_toml = read_config_file(build_config_path())

    parser = argparse.ArgumentParser(
        description="Generated CLI parser from YAML configuration",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    option_dest_by_alias: dict[str, str] = {}
    default_by_dest: dict[str, Any] = {}

    def add_arguments(group, args_dict):
        for key, options in args_dict.items():
            aliases = options.get("aliases", [])
            arg_type = options.get("type", "str")
            description = options.get("description", "")
            choices = options.get("choices")
            default = get_default_from_config(config_toml, key)
            default_by_dest[key] = default
            kwargs = {"help": description}

            if arg_type == "flag":
                kwargs["action"] = "store_true"
                kwargs["default"] = default
            elif arg_type == "str":
                kwargs["type"] = str
                kwargs["default"] = default
                if choices:
                    kwargs["choices"] = choices
            elif arg_type == "int":
                kwargs["type"] = int
                kwargs["default"] = default
            elif arg_type == "float":
                kwargs["type"] = float
                kwargs["default"] = default
            elif arg_type == "list":
                # Most list options require at least one value.  Only options
                # explicitly marked in the YAML may use an empty list as an
                # active sentinel (for example, a repository-wide notebook scan).
                kwargs["nargs"] = "*" if options.get("allow_empty", False) else "+"
                kwargs["type"] = str
                kwargs["default"] = default
            else:
                raise ValueError(f"Unsupported type '{arg_type}' for argument '{key}'")

            group.add_argument(*aliases, **kwargs)
            for alias in aliases:
                if alias.startswith("-"):
                    option_dest_by_alias[alias] = key

    core_args = {k: v for k, v in config_yaml.items() if not isinstance(v, dict) or "type" in v}
    add_arguments(parser, core_args)

    for group_name, group_args in config_yaml.items():
        if isinstance(group_args, dict) and "type" not in group_args:
            if group_args.get("metadata_only", False):
                continue
            if extra_sections and group_name not in extra_sections:
                continue
            arg_group = parser.add_argument_group(f"{group_name} arguments")
            add_arguments(arg_group, group_args)

    _attach_explicit_cli_args_tracking(parser, option_dest_by_alias, default_by_dest)
    return parser


def apply_argument_descriptions_from_yaml(parser: argparse.ArgumentParser, sections: list[str]) -> None:
    """Override argument help text from YAML metadata for options added by custom parser wiring."""
    config_yaml = read_arguments_file(build_arguments_path())
    description_by_alias = {}
    for section_name in sections:
        section = config_yaml.get(section_name, {})
        if not isinstance(section, dict):
            continue
        for key, options in section.items():
            if key == "metadata_only" or not isinstance(options, dict):
                continue
            description = options.get("description")
            if description is None:
                continue
            for alias in options.get("aliases", []):
                description_by_alias[alias] = description

    for action in parser._actions:
        for option_string in action.option_strings:
            if option_string in description_by_alias:
                action.help = description_by_alias[option_string]
                break


def _attach_explicit_cli_args_tracking(
    parser: argparse.ArgumentParser,
    option_dest_by_alias: dict[str, str],
    default_by_dest: dict[str, Any],
) -> None:
    original_parse_args = parser.parse_args
    config_file_aliases = [alias for alias, dest in option_dest_by_alias.items() if dest == "config_file"]

    def parse_args(args=None, namespace=None):
        raw_args = sys.argv[1:] if args is None else list(args)
        defaults = default_by_dest.copy()

        # The custom config file is only known at parse time, so its values replace the packaged defaults here.
        config_file = _find_config_file_arg(raw_args, config_file_aliases)
        if config_file:
            config_file = os.path.expanduser(config_file)
        if config_file and os.path.exists(config_file):
            config_data = load_config_data(config_file)
            defaults = {dest: get_default_from_config(config_data, dest) for dest in default_by_dest}
        parser.set_defaults(**defaults)

        parsed = original_parse_args(args, namespace)
        explicit_cli_args = set()
        for token in raw_args:
            option = token.split("=", 1)[0]
            if option in option_dest_by_alias:
                explicit_cli_args.add(option_dest_by_alias[option])
        setattr(parsed, "_explicit_cli_args", explicit_cli_args)
        setattr(parsed, "_cli_defaults", defaults)
        return parsed

    parser.parse_args = parse_args


def _find_config_file_arg(raw_args: list[str], aliases: list[str]) -> str | None:
    """Extract the --config-file value from raw CLI tokens without running the full parser."""
    if not aliases:
        return None
    pre_parser = argparse.ArgumentParser(add_help=False)
    pre_parser.add_argument(*aliases, dest="config_file", type=str, default=None)
    known, _ = pre_parser.parse_known_args(raw_args)
    return known.config_file


def get_keys_from_group_in_yaml(group_name: str) -> list:
    data = read_arguments_file(build_arguments_path())
    keys = []
    for key, params in data.items():
        if key == group_name:
            keys.extend(list(params.keys()))
    return keys


def read_arguments_file_flat(yaml_path: str, *, include_metadata_only: bool = False) -> dict:
    """
    Read YAML arguments file and flatten nested groups into a single dict.

    Metadata-only groups are excluded by default because they do not define
    parser arguments. Callers that need their descriptions can opt in.
    """
    data = read_arguments_file(yaml_path)
    flat_data = {}

    for key, value in data.items():
        if isinstance(value, dict) and value.get("metadata_only", False):
            if not include_metadata_only:
                continue
            value = {subkey: subvalue for subkey, subvalue in value.items() if subkey != "metadata_only"}
        if isinstance(value, dict) and all(isinstance(v, dict) for v in value.values()):
            for subkey, subvalue in value.items():
                flat_data[subkey] = subvalue
        else:
            flat_data[key] = value

    return flat_data


def get_default_from_config(config: dict, key: str) -> Any:
    """
    Find default value for a key in config dict by searching all top-level sections.
    """
    for section, values in config.items():
        if isinstance(values, dict) and key in values:
            return values[key]
    return None


def read_arguments_file(yaml_path: str) -> dict:
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data


def read_config_file(toml_path: str) -> dict[str, Any]:
    """Load TOML config as a nested dict."""
    with open(toml_path, "rb") as f:
        data = tomli.load(f)
    return {k.lower(): v for k, v in data.items()}


def deep_merge_dicts(base: dict, override: dict) -> dict:
    """
    Recursively merge two dicts into a new one.

    Nested dicts are merged key by key; any other value from override (including lists) replaces the base value.
    """
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge_dicts(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config_data(custom_path: str | None = None, default_path: str | None = None) -> dict[str, Any]:
    """
    Load the packaged config.toml, deep-merged with an optional custom config file on top.

    Args:
        custom_path (str | None): Path to a user TOML file that only needs the keys it overrides.
        default_path (str | None): Base config path; defaults to the packaged config.toml.

    Returns:
        dict[str, Any]: Merged configuration data.
    """
    config_data = read_config_file(default_path or build_config_path())
    if custom_path:
        config_data = deep_merge_dicts(config_data, read_config_file(custom_path))
    return config_data
