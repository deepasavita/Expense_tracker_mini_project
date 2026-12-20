from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('delete/<int:id>/', views.delete_transaction, name='delete_transaction'),
    path('edit/<int:id>/', views.edit_transaction, name='edit_transaction'),
    path('import/', views.import_statement, name='import_statement'),

]