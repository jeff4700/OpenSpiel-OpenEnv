# Copyright (c) Meta Platforms, Inc. and affiliates.
# All rights reserved.
#
# This source code is licensed under the BSD-style license found in the
# LICENSE file in the root directory of this source tree.

"""
FastAPI application for the OpenSpiel Environment.

This module creates an HTTP server that exposes OpenSpiel games
over HTTP endpoints, making them compatible with HTTPEnvClient.

Usage:
    # Development (with auto-reload):
    uvicorn envs.openspiel_env.server.app:app --reload --host 0.0.0.0 --port 8000

    # Production:
    uvicorn envs.openspiel_env.server.app:app --host 0.0.0.0 --port 8000 --workers 4

    # Or run directly:
    python -m envs.openspiel_env.server.app

Environment variables:
    OPENSPIEL_GAME: Game name to serve (default: "catch")
    OPENSPIEL_AGENT_PLAYER: Agent player ID (default: 0)
    OPENSPIEL_OPPONENT_POLICY: Opponent policy (default: "random")
"""

import os
import yaml

from core.env_server import create_app

from ..models import OpenSpielAction, OpenSpielObservation
from .openspiel_environment import OpenSpielEnvironment

def load_config(config_file=None):
    """
    Load configuration from a YAML file, with fallback to environment variables.
    
    Args:
        config_file: Path to YAML configuration file. 
                     If None, will look for 'configure.yaml' or 'configure.yml' in current directory.
    
    Returns:
        dict: Configuration parameters
    """
    # Default configuration
    defaults = {
        "game_name": "catch",
        "agent_player": 0,
        "opponent_policy": "random"
    }
    
    config = {}
    
    # Try to find and load config file
    if config_file is None:
        # Look for configure.yaml or configure.yml in current directory
        config_dir = os.path.dirname(os.path.abspath(__file__))
        for filename in ["configure.yaml", "configure.yml"]:
            potential_path = os.path.join(config_dir, filename)
            if os.path.exists(potential_path):
                config_file = potential_path
                break
    
    # Load from YAML file if it exists
    if config_file and os.path.exists(config_file):
        with open(config_file, 'r') as f:
            yaml_config = yaml.safe_load(f) or {}
        # Map YAML keys to internal config keys
        if "OPENSPIEL_GAME" in yaml_config:
            config["game_name"] = yaml_config["OPENSPIEL_GAME"]
        if "OPENSPIEL_AGENT_PLAYER" in yaml_config:
            config["agent_player"] = yaml_config["OPENSPIEL_AGENT_PLAYER"]
        if "OPENSPIEL_OPPONENT_POLICY" in yaml_config:
            config["opponent_policy"] = yaml_config["OPENSPIEL_OPPONENT_POLICY"]
        print(f"Loaded configuration from {config_file}")
    else:
        print("No YAML configuration file found, using environment variables and defaults")
    
    # Priority: config file > environment variables > defaults
    env_mapping = {
        "game_name": "OPENSPIEL_GAME",
        "agent_player": "OPENSPIEL_AGENT_PLAYER",
        "opponent_policy": "OPENSPIEL_OPPONENT_POLICY"
    }
    
    result = {}
    for key, env_var in env_mapping.items():
        if key in config:
            # Use value from config file
            result[key] = config[key]
        elif env_var in os.environ:
            # Fall back to environment variable
            value = os.getenv(env_var)
            # Convert to appropriate type based on default
            if isinstance(defaults[key], int):
                result[key] = int(value)
            else:
                result[key] = value
        else:
            # Use default value
            result[key] = defaults[key]
    
    return result


# Load configuration
config = load_config()
game_name = config["game_name"]
agent_player = config["agent_player"]
opponent_policy = config["opponent_policy"]

# Create the environment instance
env = OpenSpielEnvironment(
    game_name=game_name,
    agent_player=agent_player,
    opponent_policy=opponent_policy,
)

# Create the FastAPI app with web interface and README integration
app = create_app(env, OpenSpielAction, OpenSpielObservation, env_name="openspiel_env")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
