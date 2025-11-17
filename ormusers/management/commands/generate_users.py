from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker
import random 
from ormusers.models import CustomUser

class Command(BaseCommand):
    help = "Generate 10000 fake users"

    def handle(self, *args, **kwargs):
        fake = Faker()
        departments = ["It", "HR", "Sales", "Finance"]
        roles = ["admin", "manager", "employee"]

        batch_size = 1000
        users_list = []

        temp_user = CustomUser()
        temp_user.set_password("12345")
        hashed_password = temp_user.password

        for _ in range(10000):
            users_list.append(CustomUser(
                email=fake.unique.email(),
                username=fake.user_name(),
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                phone=fake.phone_number(),
                city=fake.city(),
                country=fake.country(),
                department=random.choice(departments),
                role=random.choice(roles),
                birth_date=fake.date_between(start_date="-50y", end_date="-20y"),
                salary=random.randint(100000, 1000000),
                password=hashed_password
            ))

            if len(users_list) >= batch_size:
                CustomUser.objects.bulk_create(users_list)
                users_list = []
                print("Saved batch of 1000 users")
        if users_list:
            CustomUser.objects.bulk_create(users_list)

        print("DONE: 10000 users created.")        