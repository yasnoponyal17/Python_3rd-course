# Лабораторная работа 3. RPC. gRPC. Protobuf

## Постановка задачи
Изучите [пример](https://drive.google.com/file/d/1Jm3R78LdC6KRbwZVnBy9fzYP8_r6RchC/view) в колабе и выполните шаги, указанные там. Предоставьте ссылку на репозиторий GitHub со всеми необходимыми компонентами для развертывания.

В репозитории отразите отчет с помощью файла с разметкой Markdown, где демонстрировался бы процесс развертывания и работы сервиса.

Замечание

Предполагается, что эта работа выполняется локально, не смотря на то, что написано в самом колабе. Поэтому адаптируйте с помощью LLM те команды по настройке среды, которые вы найдете в борде. Они изменятся минимально. 

## Структура проекта
```text
├── README.md
├── compose.yaml
├── .dockerignore
├── images/
├── protos/
│   └── recommendations.proto
├── marketplace/
│   ├── Dockerfile
│   ├── marketplace.py
│   ├── requirements.txt
│   └── test_marketplace.py
└── recommendations/
    ├── Dockerfile
    ├── recommendations.py
    ├── requirements.txt
    └── test_recommendations.py
```

## Развёртывание и демонстрация работы

### Запуск через Docker Compose
Для сборки образов и запуска сервисов в изолированной сети Docker в корневой директории проекта выполняется команда:

```bash
docker compose up --build -d
```

При сборке каждого образа код из общего контракта `protos/recommendations.proto` генерируется автоматически с помощью `grpc_tools.protoc`. Локально сгенерированные `*_pb2*.py` и кэш исключены через `.dockerignore`. Порт внутреннего gRPC-сервиса `recommendations` (`50051`) наружу не публикуется — к нему обращается только `marketplace` по имени сервиса в сети Docker (`RECOMMENDATIONS_HOST=recommendations`).

Проверка статуса контейнеров:
```bash
docker compose ps
```
![docker compose ps](images/docker-compose.png)

### Проверка веб-интерфейса и REST API
Автоматически сгенерированная документация OpenAPI (Swagger) доступна по адресу `http://127.0.0.1:8000/docs`:

![swagger](images/swagger.png)

При переходе на главную страницу с указанием параметра `category` рендерится HTML-страница с рекомендациями выбранной категории:

![page](images/page.png)

Проверка конечной точки API через терминал с помощью `curl`:

![curl success](images/curl-1.png)

Проверка валидации параметров FastAPI (при превышении лимита `max_results` возвращается HTTP `422` до обращения к gRPC):

![curl error](images/curl-2.png)

### Тестирование и отказоустойчивость
Запуск модульных и серверных тестов `recommendations`, а также интеграционных тестов `marketplace` внутри контейнеров:

```bash
docker compose exec recommendations pytest -v
docker compose exec marketplace pytest -v test_marketplace.py
```
![pytest](images/test-1.png)
![pytest](images/test-2.png)

Проверка поведения при недоступности внутреннего сервиса `recommendations` (Marketplace не падает, а возвращает `HTTP 503 Service Unavailable`):

```bash
docker compose stop recommendations
curl -i "[http://127.0.0.1:8000/api/v1/recommendations?user_id=1](http://127.0.0.1:8000/api/v1/recommendations?user_id=1)"
docker compose start recommendations
```
![failover 503](images/failover-503.png)

Остановка и удаление контейнеров и сети:
```bash
docker compose down
```

## Упражнения для самопроверки

### Упражнение 1. Добавление метода `SayGoodbye` в `Greeter`
Изменения в `helloworld.proto`:
```protobuf
service Greeter {
  rpc SayHello (HelloRequest) returns (HelloReply);
  rpc SayHelloAgain (HelloRequest) returns (HelloReply);
  rpc SayGoodbye (GoodbyeRequest) returns (GoodbyeReply);
}

message GoodbyeRequest {
  string name = 1;
}

message GoodbyeReply {
  string message = 1;
}
```

Перегенерация кода:
```bash
python -m grpc_tools.protoc -I protos --python_out=. --pyi_out=. --grpc_python_out=. protos/helloworld.proto
```

Реализация на сервере (`greeter_server.py`):
```python
class Greeter(helloworld_pb2_grpc.GreeterServicer):
    # существующие методы
    def SayGoodbye(self, request, context):
        return helloworld_pb2.GoodbyeReply(message=f"Goodbye, {request.name}!")
```

Вызов на клиенте (`greeter_client.py`):
```python
response = stub.SayGoodbye(helloworld_pb2.GoodbyeRequest(name="Heisenberg"), timeout=5)
print("Greeter client received:", response.message)
```

### Упражнение 2. Ручное вычисление `varint` для `Demo(a=300)`
Поле `int32 a = 1` имеет номер `1` и `wire_type = 0` (`VARINT`):
1. Ключ поля: `(1 << 3) | 0 = 8` → `0x08` (1 байт).
2. Значение 300: в двоичном виде `300 = 100101100₂`. Разбиваем справа налево по 7 бит:
   * младшие 7 бит: `0101100` (`0x2C`), добавляем старший бит продолжения `1` → `10101100₂ = 0xAC`;
   * старшие 7 бит: `0000010` (`0x02`), старший бит `0` (последний байт) → `0x02`.
3. Итог: `08 AC 02` - 3 байта.

### Упражнение 3. Фильтрация прочитанных книг и совместимость схем
В `protos/recommendations.proto` в `RecommendationRequest` добавлено поле `repeated int32 exclude_ids = 4;`, в `recommendations/recommendations.py` реализована фильтрация, в `recommendations/test_recommendations.py` добавлены тесты на частичное и полное исключение книг, а в `marketplace/marketplace.py` параметр `exclude_ids` проброшен в REST API.

**Обратная совместимость:** старый клиент `Marketplace` (собранный по схеме без поля `exclude_ids`) продолжает корректно работать с новым `Recommendations` без перегенерации кода — поле `4` отсутствует в байтах запроса, поэтому на сервере `request.exclude_ids` принимает значение по умолчанию (пустой список).

### Упражнение 4. Клиентский поток `AddBooks` в `LibraryService`
Изменения в `library_service.proto`:
```protobuf
service LibraryService {
  // существующие методы
  rpc AddBooks (stream Book) returns (Report);
}
```

Реализация на сервере (`library_server.py`):
```python
def AddBooks(self, request_iterator, context):
    for book in request_iterator:
        self._books[book.id] = book
    by_genre = Counter(
        library_pb2.Genre.Name(book.genre) for book in self._books.values()
    )
    return library_service_pb2.Report(
        total_books=len(self._books),
        books_by_genre=by_genre,
    )
```

### Упражнение 5. Параметр `category` на главной странице и тест `400`
Реализовано в `marketplace/marketplace.py` (параметр `category` в обработчике `/`) и проверено в `marketplace/test_marketplace.py`:
* `test_homepage_renders_books` проверяет рендер HTML-страницы для `?category=science_fiction`;
* `test_returns_400_on_grpc_invalid_argument` обращается к `Recommendations` с `max_results=0`, получает gRPC-ошибку `INVALID_ARGUMENT` и проверяет преобразование в HTTP `400`.