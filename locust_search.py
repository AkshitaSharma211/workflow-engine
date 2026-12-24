import os
from locust import HttpUser, task, between

class Searcher(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        self.client.post("/login", json={
            "email": os.environ["TEST_EMAIL"],
            "password": os.environ["TEST_PASSWORD"],
        })

    @task
    def search(self):
        self.client.get("/jobs")
