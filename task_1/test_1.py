import unittest
from parameterized import parameterized

class FlatIterator:

    def __init__(self, list_of_list):
        self.list_of_list = list_of_list
        self.outer_index = 0
        self.inner_index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self.outer_index < len(self.list_of_list):
            current_list = self.list_of_list[self.outer_index]
            if self.inner_index < len(current_list):
                item = current_list[self.inner_index]
                self.inner_index += 1
                return item
            else:
                self.outer_index += 1
                self.inner_index = 0
        
        raise StopIteration

class TestFlatIterator(unittest.TestCase):

    @parameterized.expand([
        (
            [
                ['a', 'b', 'c'],
                ['d', 'e', 'f', 'h', False],
                [1, 2, None]
            ],
            ['a', 'b', 'c', 'd', 'e', 'f', 'h', False, 1, 2, None]
        ),
        (
            [
                [1, 2, 3],
                [],
                [4, 5]
            ],
            [1, 2, 3, 4, 5]
        ),
        (
            [
                [],
                ['a', 'b'],
                []
            ],
            ['a', 'b']
        ),
        (
            [[]],
            []
        ),
        (
            [
                [None, True],
                [-1, 0]
            ],
            [None, True, -1, 0]
        )
    ])
    def test_flat_iterator(self, input_list, expected):
        iterator = FlatIterator(input_list)
        result = list(iterator)
        self.assertEqual(result, expected)

    def test_empty_iterator(self):
        iterator = FlatIterator([[]])
        with self.assertRaises(StopIteration):
            next(iterator)

if __name__ == '__main__':
    unittest.main()