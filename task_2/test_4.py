import unittest
from unittest.mock import patch, MagicMock
import requests


class TestYandexDiskAPI(unittest.TestCase):
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.token = "test_token"
        self.folder_name = "test_folder"
        self.base_url = "https://cloud-api.yandex.net/v1/disk/resources"
        self.headers = {
            "Authorization": f"OAuth {self.token}",
            "Content-Type": "application/json"
        }

    def test_create_folder_success(self):
        """Позитивный тест: успешное создание папки"""
        with patch('requests.put') as mock_put:
            # Мокаем успешный ответ
            mock_response = MagicMock()
            mock_response.status_code = 201
            mock_response.json.return_value = {
                "href": f"{self.base_url}/{self.folder_name}",
                "method": "GET",
                "templated": False
            }
            mock_put.return_value = mock_response

            # Вызываем API
            response = requests.put(
                self.base_url,
                params={"path": self.folder_name},
                headers=self.headers
            )

            # Проверяем вызов API
            mock_put.assert_called_once_with(
                self.base_url,
                params={"path": self.folder_name},
                headers=self.headers
            )
            
            # Проверяем ответ
            self.assertEqual(response.status_code, 201)
            self.assertIn("href", response.json())
            self.assertEqual(response.json()["method"], "GET")

    def test_create_folder_already_exists(self):
        """Негативный тест: папка уже существует"""
        with patch('requests.put') as mock_put:
            # Мокаем ответ с ошибкой "уже существует"
            mock_response = MagicMock()
            mock_response.status_code = 409
            mock_response.json.return_value = {
                "message": "Папка уже существует",
                "description": "Resource already exists",
                "error": "DiskPathExistsError"
            }
            mock_put.return_value = mock_response

            response = requests.put(
                self.base_url,
                params={"path": self.folder_name},
                headers=self.headers
            )

            self.assertEqual(response.status_code, 409)
            self.assertEqual(response.json()["error"], "DiskPathExistsError")
            self.assertIn("уже существует", response.json()["message"])

    def test_create_folder_unauthorized(self):
        """Негативный тест: неавторизованный доступ"""
        with patch('requests.put') as mock_put:
            # Мокаем ответ с ошибкой авторизации
            mock_response = MagicMock()
            mock_response.status_code = 401
            mock_response.json.return_value = {
                "message": "Не авторизован",
                "description": "Unauthorized",
                "error": "UnauthorizedError"
            }
            mock_put.return_value = mock_response

            response = requests.put(
                self.base_url,
                params={"path": self.folder_name},
                headers=self.headers
            )

            self.assertEqual(response.status_code, 401)
            self.assertEqual(response.json()["error"], "UnauthorizedError")

    def test_create_folder_forbidden(self):
        """Негативный тест: недостаточно прав"""
        with patch('requests.put') as mock_put:
            # Мокаем ответ с ошибкой доступа
            mock_response = MagicMock()
            mock_response.status_code = 403
            mock_response.json.return_value = {
                "message": "API недоступно. Ваши файлы занимают больше места, чем положено по тарифу",
                "description": "Forbidden",
                "error": "DiskQuotaExceededError"
            }
            mock_put.return_value = mock_response

            response = requests.put(
                self.base_url,
                params={"path": self.folder_name},
                headers=self.headers
            )

            self.assertEqual(response.status_code, 403)
            self.assertEqual(response.json()["error"], "DiskQuotaExceededError")

    def test_create_folder_bad_request(self):
        """Негативный тест: неверный запрос"""
        with patch('requests.put') as mock_put:
            # Мокаем ответ с ошибкой валидации
            mock_response = MagicMock()
            mock_response.status_code = 400
            mock_response.json.return_value = {
                "message": "Некорректные данные",
                "description": "Bad Request",
                "error": "FieldValidationError"
            }
            mock_put.return_value = mock_response

            response = requests.put(
                self.base_url,
                params={"path": ""},  # Пустой путь
                headers=self.headers
            )

            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json()["error"], "FieldValidationError")

    def test_create_folder_not_found(self):
        """Негативный тест: родительская папка не найдена"""
        with patch('requests.put') as mock_put:
            # Мокаем ответ с ошибкой "не найдено"
            mock_response = MagicMock()
            mock_response.status_code = 404
            mock_response.json.return_value = {
                "message": "Родительская папка не найдена",
                "description": "Not Found",
                "error": "DiskNotFoundError"
            }
            mock_put.return_value = mock_response

            response = requests.put(
                self.base_url,
                params={"path": "nonexistent_parent/test_folder"},
                headers=self.headers
            )

            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.json()["error"], "DiskNotFoundError")

    def test_create_folder_server_error(self):
        """Негативный тест: внутренняя ошибка сервера"""
        with patch('requests.put') as mock_put:
            # Мокаем ответ с внутренней ошибкой сервера
            mock_response = MagicMock()
            mock_response.status_code = 500
            mock_response.json.return_value = {
                "message": "Внутренняя ошибка сервера",
                "description": "Internal Server Error",
                "error": "ServerError"
            }
            mock_put.return_value = mock_response

            response = requests.put(
                self.base_url,
                params={"path": self.folder_name},
                headers=self.headers
            )

            self.assertEqual(response.status_code, 500)
            self.assertEqual(response.json()["error"], "ServerError")

    def test_create_folder_network_error(self):
        """Негативный тест: ошибка сети"""
        with patch('requests.put') as mock_put:
            # Мокаем исключение при сетевой ошибке
            mock_put.side_effect = requests.exceptions.ConnectionError("Сетевая ошибка")

            with self.assertRaises(requests.exceptions.ConnectionError):
                requests.put(
                    self.base_url,
                    params={"path": self.folder_name},
                    headers=self.headers
                )

    def test_create_folder_timeout(self):
        """Негативный тест: таймаут запроса"""
        with patch('requests.put') as mock_put:
            # Мокаем исключение при таймауте
            mock_put.side_effect = requests.exceptions.Timeout("Таймаут запроса")

            with self.assertRaises(requests.exceptions.Timeout):
                requests.put(
                    self.base_url,
                    params={"path": self.folder_name},
                    headers=self.headers,
                    timeout=5
                )


class TestYandexDiskIntegration(unittest.TestCase):
    """Интеграционные тесты с проверкой наличия папки в списке файлов"""
    
    def setUp(self):
        self.token = "test_token"
        self.folder_name = "test_folder"
        self.base_url = "https://cloud-api.yandex.net/v1/disk/resources"
        self.headers = {
            "Authorization": f"OAuth {self.token}",
            "Content-Type": "application/json"
        }

    @patch('requests.put')
    @patch('requests.get')
    def test_folder_appears_in_list_after_creation(self, mock_get, mock_put):
        """Позитивный тест: папка появляется в списке файлов после создания"""
        # Мокаем создание папки
        mock_put_response = MagicMock()
        mock_put_response.status_code = 201
        mock_put.return_value = mock_put_response

        # Мокаем получение списка файлов (папка присутствует)
        mock_get_response = MagicMock()
        mock_get_response.status_code = 200
        mock_get_response.json.return_value = {
            "items": [
                {
                    "path": f"disk:/{self.folder_name}",
                    "type": "dir",
                    "name": self.folder_name,
                    "modified": "2024-01-01T00:00:00Z"
                }
            ],
            "limit": 20,
            "offset": 0
        }
        mock_get.return_value = mock_get_response

        # Создаем папку
        create_response = requests.put(
            self.base_url,
            params={"path": self.folder_name},
            headers=self.headers
        )
        
        # Получаем список файлов
        list_response = requests.get(
            self.base_url,
            params={"path": "/", "limit": 20},
            headers=self.headers
        )

        # Проверяем создание
        self.assertEqual(create_response.status_code, 201)
        
        # Проверяем наличие в списке
        self.assertEqual(list_response.status_code, 200)
        items = list_response.json()["items"]
        folder_found = any(item["name"] == self.folder_name and item["type"] == "dir" 
                          for item in items)
        self.assertTrue(folder_found, "Папка должна присутствовать в списке файлов")

    @patch('requests.put')
    @patch('requests.get')
    def test_folder_not_in_list_when_creation_failed(self, mock_get, mock_put):
        """Негативный тест: папка не появляется в списке при ошибке создания"""
        # Мокаем ошибку создания папки
        mock_put_response = MagicMock()
        mock_put_response.status_code = 409  # Уже существует
        mock_put.return_value = mock_put_response

        # Мокаем получение списка файлов (папка отсутствует)
        mock_get_response = MagicMock()
        mock_get_response.status_code = 200
        mock_get_response.json.return_value = {
            "items": [
                {
                    "path": "disk:/other_folder",
                    "type": "dir",
                    "name": "other_folder",
                    "modified": "2024-01-01T00:00:00Z"
                }
            ],
            "limit": 20,
            "offset": 0
        }
        mock_get.return_value = mock_get_response

        # Пытаемся создать папку (должно вернуть ошибку)
        create_response = requests.put(
            self.base_url,
            params={"path": self.folder_name},
            headers=self.headers
        )
        
        # Получаем список файлов
        list_response = requests.get(
            self.base_url,
            params={"path": "/", "limit": 20},
            headers=self.headers
        )

        # Проверяем ошибку создания
        self.assertEqual(create_response.status_code, 409)
        
        # Проверяем отсутствие в списке
        self.assertEqual(list_response.status_code, 200)
        items = list_response.json()["items"]
        folder_found = any(item["name"] == self.folder_name for item in items)
        self.assertFalse(folder_found, "Папка не должна присутствовать в списке файлов")


if __name__ == '__main__':
    unittest.main(verbosity=2)