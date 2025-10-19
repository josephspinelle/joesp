import pytest

# Test if config is valid
def test_json_is_valid():
    try:
        with open("dags/edw_configs/shipper360.json") as json_config:
            import json
            json.load(json_config)
        assert True, "Json is valid"
    except ValueError as e:
        assert False , "Json is invalid"

# Test if dag_id is correct
def test_dag_id_is_correct():
    with open("dags/edw_configs/shipper360.json") as json_config:
        import json
        config_data = json.load(json_config)
        assert config_data["dag_setting"]["dag_id"] == "DE-EDWETL-SHIPPER360", "Dag id is in expected format (DE-EDWETL-<<dataset>>)"

# Test if task and dependencies have docker component
def test_config_has_docker():
    with open("dags/edw_configs/shipper360.json") as json_config:
        import json
        config_data = json.load(json_config)
        for task in config_data["tasks"]:
            assert "docker_image" in task, "Check if docker is present"
            if 'dependencies' in task:
                for dependency in task["dependencies"]:
                    assert "docker_image" in dependency, "Check if docker is present"

