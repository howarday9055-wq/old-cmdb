#!/usr/bin/env python
# _*_ coding: utf-8 _*_
"""
Name: high_object.py
Author: dengchao
Time: 2018/8/21 13:23
Illustration: 
"""

class Fib:
    def __init__(self):
        self.a, self.b = 0, 1

    def __iter__(self):
        return self

    def __next__(self):
        self.a, self.b = self.b, self.a + self.b
        if self.a > 100000:
            raise StopIteration
        return self.a

    def __getitem__(self, item):
        a, b = 1, 1
        for x in range(item):
            a, b = b, a + b
        return a

    def __call__(self, *args, **kwargs):
        print("args: %s" % [item for item in args])
        print("kwargs: %s" % [(key, value) for key, value in kwargs.items()])


if __name__ == "__main__":
    f = Fib()
    f(1,2,3,4,5, a='apple', b='banana', c='cherry')