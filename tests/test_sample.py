"""Sample tests that demonstrate TestFlow's test runner capabilities."""
import time
import math


class TestMathOperations:
    def test_addition(self):
        assert 2 + 2 == 4

    def test_subtraction(self):
        assert 10 - 3 == 7

    def test_multiplication(self):
        assert 5 * 6 == 30

    def test_division(self):
        assert 100 / 4 == 25.0

    def test_integer_division(self):
        assert 17 // 3 == 5

    def test_modulo(self):
        assert 17 % 3 == 2

    def test_power(self):
        assert 2 ** 10 == 1024


class TestStringOperations:
    def test_concatenation(self):
        assert "Hello" + " " + "World" == "Hello World"

    def test_upper(self):
        assert "testflow".upper() == "TESTFLOW"

    def test_lower(self):
        assert "TESTFLOW".lower() == "testflow"

    def test_strip(self):
        assert "  hello  ".strip() == "hello"

    def test_split(self):
        assert "a,b,c".split(",") == ["a", "b", "c"]

    def test_replace(self):
        assert "foo bar".replace("foo", "baz") == "baz bar"

    def test_contains(self):
        assert "flow" in "testflow"

    def test_startswith(self):
        assert "TestFlow".startswith("Test")

    def test_endswith(self):
        assert "TestFlow".endswith("Flow")


class TestListOperations:
    def test_append(self):
        lst = [1, 2, 3]
        lst.append(4)
        assert lst == [1, 2, 3, 4]

    def test_extend(self):
        lst = [1, 2]
        lst.extend([3, 4])
        assert lst == [1, 2, 3, 4]

    def test_sort(self):
        lst = [3, 1, 4, 1, 5]
        assert sorted(lst) == [1, 1, 3, 4, 5]

    def test_reverse(self):
        assert list(reversed([1, 2, 3])) == [3, 2, 1]

    def test_slice(self):
        assert [0, 1, 2, 3, 4][1:4] == [1, 2, 3]

    def test_len(self):
        assert len([1, 2, 3, 4, 5]) == 5

    def test_sum(self):
        assert sum([1, 2, 3, 4, 5]) == 15

    def test_max_min(self):
        assert max([3, 1, 4, 1, 5]) == 5
        assert min([3, 1, 4, 1, 5]) == 1


class TestDictOperations:
    def test_get(self):
        d = {"key": "value"}
        assert d.get("key") == "value"
        assert d.get("missing", "default") == "default"

    def test_keys_values(self):
        d = {"a": 1, "b": 2}
        assert set(d.keys()) == {"a", "b"}
        assert set(d.values()) == {1, 2}

    def test_update(self):
        d = {"a": 1}
        d.update({"b": 2})
        assert d == {"a": 1, "b": 2}

    def test_pop(self):
        d = {"a": 1, "b": 2}
        val = d.pop("a")
        assert val == 1
        assert "a" not in d


class TestMathModule:
    def test_sqrt(self):
        assert math.sqrt(144) == 12.0

    def test_pi(self):
        assert round(math.pi, 5) == 3.14159

    def test_ceil_floor(self):
        assert math.ceil(4.2) == 5
        assert math.floor(4.8) == 4

    def test_abs(self):
        assert abs(-42) == 42


class TestEdgeCases:
    def test_empty_list(self):
        assert len([]) == 0

    def test_empty_string(self):
        assert len("") == 0

    def test_none_check(self):
        val = None
        assert val is None

    def test_boolean_logic(self):
        assert True and True
        assert not (True and False)
        assert True or False

    def test_type_checks(self):
        assert isinstance(42, int)
        assert isinstance("hello", str)
        assert isinstance([1, 2], list)
        assert isinstance({"a": 1}, dict)

    def test_intentional_failure(self):
        """This test intentionally fails to demonstrate failure reporting."""
        result = 1 + 1
        assert result == 3, f"Expected 3 but got {result}"
