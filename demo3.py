class Person:
    def __init__(self,name,age):
        self.name=name
        self.age=age

    def display(self):
        print(f"Name:{self.name},Age:{self.age}")

class Employee(Person):
    def __init__(self, name, age,salary):
        super().__init__(name, age)
        self.salary=salary

    def display(self):
        super().display()
        print(f"Employee:Salary:{self.salary}")

p1=Person("Streve",56)
p1.display()
e1=Employee("John",45,55000)
e1.display()

        