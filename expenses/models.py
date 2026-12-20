from django.db import models

class Expense(models.Model):
    title = models.CharField(max_length=100)
    amount = models.FloatField()
    category = models.CharField(max_length=50)
    transaction_type = models.CharField(max_length=10, default='Expense')
    date = models.DateField()
    description = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.title