class Test:
    pass
t1 = Test()
print("t1:",t1,"---- type:",type(t1))

t2 = Test()
print("t2:",t2,"---- type:",type(t2))

class Product:
     #used for write a constructor
    def __init__(self): #dunder method---Double underscore method
        self.id=1
        self.name="iMac"
        self.price=25000
        self.__desc="Costly Computer"  #__desc is used for private

    def display(self):
        print(f"Product:Id:{self.id}, Name:{self.name},Price:{self.price}")

p1=Product()
p1.display()
print("Product Name:",p1.name)     

class Person:
    def __init__(self,name,age):
        self.name=name
        self.age=age

    def display(self):
        print(f"Person name={self.name},age={self.age}")

    def can_vote(self):
        return self.age >= 18

p1 = Person("Nilesh",42)
print("p1:",p1)
p1.display()
print("p1 can vote:",p1.can_vote())

p2 = Person("Sakshi",13)
print("p2 can vote:",p2.can_vote())