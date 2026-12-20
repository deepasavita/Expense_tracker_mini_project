
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Q
from .models import Expense
import openpyxl


def home(request):
    if request.method == "POST":
        Expense.objects.create(
            title=request.POST['title'],
            amount=request.POST['amount'],
            category=request.POST['category'],
            transaction_type=request.POST['transaction_type'],
            date=request.POST['date'],
            description=request.POST.get('description', '')
        )
        return redirect('home')

    expenses = Expense.objects.all()

    income = sum(e.amount for e in expenses if e.transaction_type == "Income")
    expense = sum(e.amount for e in expenses if e.transaction_type == "Expense")

    category_summary = Expense.objects.filter(
        transaction_type="Expense"
    ).values('category').annotate(total=Sum('amount'))

    monthly_summary = Expense.objects.values(
        'date__year', 'date__month'
    ).annotate(
        income=Sum('amount', filter=Q(transaction_type="Income")),
        expense=Sum('amount', filter=Q(transaction_type="Expense"))
    ).order_by('date__year', 'date__month')

    for item in monthly_summary:
        item['savings'] = (item['income'] or 0) - (item['expense'] or 0)

    return render(request, 'expenses/home.html', {
        'expenses': expenses,
        'income': income,
        'expense': expense,
        'balance': income - expense,
        'category_summary': category_summary,
        'monthly_summary': monthly_summary
    })


def delete_transaction(request, id):
    if request.method == "POST":
        transaction = get_object_or_404(Expense, id=id)
        transaction.delete()

    return redirect('home')


def edit_transaction(request, id):
    transaction = get_object_or_404(Expense, id=id)

    if request.method == "POST":
        transaction.title = request.POST['title']
        transaction.amount = request.POST['amount']
        transaction.category = request.POST['category']
        transaction.transaction_type = request.POST['transaction_type']
        transaction.date = request.POST['date']
        transaction.description = request.POST.get('description', '')
        transaction.save()

        return redirect('home')

    return render(request, 'expenses/edit.html', {
        'transaction': transaction
    })


def import_statement(request):
    if request.method == "POST":
        file = request.FILES['file']
        sheet = openpyxl.load_workbook(file).active

        for row in sheet.iter_rows(min_row=5, values_only=True):
            date, title, debit, credit, balance = row

            if not date or not title:
                continue

            if debit:
                amount, kind = debit, "Expense"
            elif credit:
                amount, kind = credit, "Income"
            else:
                continue

            text = str(title).lower()

            if "grocery" in text or "food" in text:
                category = "Food"
            elif "travel" in text:
                category = "Travel"
            elif "shopping" in text:
                category = "Shopping"
            elif "salary" in text:
                category = "Salary"
            elif "freelance" in text:
                category = "Freelance"
            else:
                category = "Other"

            Expense.objects.create(
                title=str(title),
                amount=amount,
                category=category,
                transaction_type=kind,
                date=date,
                description=str(title)
            )

        return redirect('home')

    return redirect('home')
