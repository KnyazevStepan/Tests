import os
import unittest
import datetime
from unittest.mock import patch, mock_open
import tempfile
import shutil

def logger(old_function):
    def new_function(*args, **kwargs):
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result = old_function(*args, **kwargs)
        log_entry = (
            f"{current_time} - {old_function.__name__} - args: {args} - kwargs: {kwargs} - result: {result}\n"
        )
        with open('main.log', 'a', encoding='utf-8') as log_file:
            log_file.write(log_entry)
        return result
    return new_function

class TestLoggerDecorator(unittest.TestCase):

    def setUp(self):
        """Подготовка перед каждым тестом"""
        self.test_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        os.chdir(self.test_dir)

    def tearDown(self):
        """Очистка после каждого теста"""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.test_dir)

    def test_log_file_creation(self):
        """Тест создания файла лога"""
        # Убедимся, что файла нет
        self.assertFalse(os.path.exists('main.log'))
        
        @logger
        def test_func():
            return "test"
        
        test_func()
        
        # Проверяем, что файл создался
        self.assertTrue(os.path.exists('main.log'))

    def test_function_result_preserved(self):
        """Тест, что декоратор не ломает возвращаемое значение функции"""
        
        @logger
        def hello_world():
            return 'Hello World'
        
        @logger
        def summator(a, b=0):
            return a + b
        
        @logger
        def div(a, b):
            return a / b

        # Проверяем возвращаемые значения
        self.assertEqual(hello_world(), 'Hello World')
        self.assertEqual(summator(2, 2), 4)
        self.assertEqual(summator(4.3, b=2.2), 6.5)
        self.assertEqual(div(6, 2), 3)

    def test_log_content_format(self):
        """Тест формата записи в лог"""
        
        @logger
        def test_function(a, b, c=10):
            return a + b + c
        
        result = test_function(1, 2, c=3)
        
        # Проверяем содержимое файла
        with open('main.log', 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Проверяем основные компоненты записи
        self.assertIn('test_function', log_content)
        self.assertIn('args: (1, 2)', log_content)
        self.assertIn('kwargs: {\'c\': 3}', log_content)
        self.assertIn('result: 6', log_content)
        
        # Проверяем формат времени (должен быть YYYY-MM-DD HH:MM:SS)
        import re
        time_pattern = r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}'
        self.assertRegex(log_content, time_pattern)

    def test_log_accumulation(self):
        """Тест накопления записей в логе при множественных вызовах"""
        
        @logger
        def simple_func(x):
            return x * 2
        
        # Вызываем функцию несколько раз
        simple_func(1)
        simple_func(2)
        simple_func(3)
        
        # Проверяем, что в логе 3 записи
        with open('main.log', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        self.assertEqual(len(lines), 3)
        
        # Проверяем, что каждая запись содержит имя функции
        for line in lines:
            self.assertIn('simple_func', line)

    @patch('builtins.open', new_callable=mock_open)
    def test_file_write_calls(self, mock_file):
        """Тест вызовов записи в файл с использованием mock"""
        
        @logger
        def mocked_function():
            return "mock_result"
        
        result = mocked_function()
        
        # Проверяем, что файл открывался для дозаписи
        mock_file.assert_called_with('main.log', 'a', encoding='utf-8')
        
        # Проверяем, что была попытка записи
        self.assertTrue(mock_file().write.called)

    def test_original_test_case_compatibility(self):
        """Тест совместимости с оригинальным тестом test_1"""
        
        # Повторяем оригинальный тест
        path = 'main.log'
        if os.path.exists(path):
            os.remove(path)

        @logger
        def hello_world():
            return 'Hello World'

        @logger
        def summator(a, b=0):
            return a + b

        @logger
        def div(a, b):
            return a / b

        self.assertEqual('Hello World', hello_world())
        result = summator(2, 2)
        self.assertIsInstance(result, int)
        self.assertEqual(result, 4)
        result = div(6, 2)
        self.assertEqual(result, 3)
        
        self.assertTrue(os.path.exists(path))

        summator(4.3, b=2.2)
        summator(a=0, b=0)

        with open(path, encoding='utf-8') as log_file:
            log_file_content = log_file.read()

        self.assertIn('summator', log_file_content)
        for item in (4.3, 2.2, 6.5):
            self.assertIn(str(item), log_file_content)

    def test_edge_cases(self):
        """Тест граничных случаев"""
        
        @logger
        def empty_func():
            pass
        
        @logger  
        def none_return():
            return None
        
        @logger
        def exception_func():
            raise ValueError("Test error")
        
        # Тест функции без return
        empty_func()
        
        # Тест функции, возвращающей None
        none_return()
        
        # Тест функции с исключением (декоратор должен пропустить исключение)
        with self.assertRaises(ValueError):
            exception_func()
        
        # Проверяем, что записи всё равно создались
        self.assertTrue(os.path.exists('main.log'))

if __name__ == '__main__':
    unittest.main(verbosity=2)