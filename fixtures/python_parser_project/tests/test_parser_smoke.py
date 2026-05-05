from parser_project.parser import parse_recipe


def test_import_and_parse_smoke():
    parse_recipe('{"name":"Soup","ingredients":["water"]}')

