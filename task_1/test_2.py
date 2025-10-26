import unittest
import types

def flat_generator(list_of_lists):
    for inner_list in list_of_lists:
        for item in inner_list:
            yield item

class TestFlatGenerator(unittest.TestCase):

    def test_generator_type(self):
        list_of_lists = [['a', 'b']]
        result = flat_generator(list_of_lists)
        self.assertIsInstance(result, types.GeneratorType)

    def test_basic_case(self):
        list_of_lists = [
            ['a', 'b', 'c'],
            ['d', 'e', 'f', 'h', False],
            [1, 2, None]
        ]
        expected = ['a', 'b', 'c', 'd', 'e', 'f', 'h', False, 1, 2, None]
        self.assertEqual(list(flat_generator(list_of_lists)), expected)

    def test_with_empty_lists(self):
        list_of_lists = [
            [1, 2, 3],
            [],
            [4, 5]
        ]
        expected = [1, 2, 3, 4, 5]
        self.assertEqual(list(flat_generator(list_of_lists)), expected)

    def test_all_empty_lists(self):
        list_of_lists = [[], [], []]
        expected = []
        self.assertEqual(list(flat_generator(list_of_lists)), expected)

    def test_single_empty_list(self):
        list_of_lists = [[]]
        expected = []
        self.assertEqual(list(flat_generator(list_of_lists)), expected)

    def test_different_data_types(self):
        list_of_lists = [
            [None, True],
            [-1, 0]
        ]
        expected = [None, True, -1, 0]
        self.assertEqual(list(flat_generator(list_of_lists)), expected)

    def test_generator_exhaustion(self):
        list_of_lists = [['a'], ['b']]
        generator = flat_generator(list_of_lists)
        
        # Получаем все элементы
        items = list(generator)
        self.assertEqual(items, ['a', 'b'])
        
        # Генератор должен быть исчерпан
        with self.assertRaises(StopIteration):
            next(generator)

if __name__ == '__main__':
    unittest.main()