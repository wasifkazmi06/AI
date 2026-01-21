import os
import yaml

class YMLReader:
    def read_yaml(file_name):
        """
        Reads a YAML file from the `config/yml` directory and returns its contents as a dictionary.

        :param file_name: Name of the YAML file (e.g., 'example.yml').
        :return: Dictionary containing the YAML file contents.
        :raises FileNotFoundError: If the file does not exist.
        :raises ValueError: If the file cannot be parsed as YAML.
        """
        base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'config', 'yml'))
        file_path = os.path.join(base_path, file_name)

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"YAML file '{file_name}' not found in '{base_path}'.")

        try:
            with open(file_path, 'r', encoding='utf-8') as yaml_file:
                return yaml.safe_load(yaml_file) or {}
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML file '{file_name}': {e}")
        
    
def load_config():
    env = os.getenv("ENV", "sbox")
    
    print(f"Loading configuration for environment: {env}")
    with open("config/yml/common.yml") as f:
        config = yaml.safe_load(f)

    with open(f"config/yml/{env}.yml") as f:
        env_config = yaml.safe_load(f)

    config.update(env_config)
    return config