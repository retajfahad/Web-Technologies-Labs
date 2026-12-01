from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Count, Sum, Avg, Max, Min, OuterRef, Subquery
from .models import Book, Address, Student, Publisher
from .forms import BookForm


def index(request):
    return render(request, "bookmodule/index.html")

def index2(request, val1 = 0):
    return HttpResponse("value1 = "+str(val1))

def list_books(request):
    return render(request, 'bookmodule/list_books.html')

def viewbook(request, bookId):
    return render(request, 'bookmodule/one_book.html')

def aboutus(request):
    return render(request, 'bookmodule/aboutus.html')


def links(request):
    return render(request, 'bookmodule/html5/links.html')

def text_formatting(request):
    return render(request, 'bookmodule/html5/text_formatting.html')

def listing(request):
    return render(request, 'bookmodule/html5/listing.html')

def tables(request):
    return render(request, 'bookmodule/html5/tables.html')


def __getBooksList():
    book1 = {'id':12344321, 'title':'Continuous Delivery', 'author':'J.Humble and D. Farley'}
    book2 = {'id':56788765,'title':'Reversing: Secrets of Reverse Engineering', 'author':'E. Eilam'}
    book3 = {'id':43211234, 'title':'The Hundred-Page Machine Learning Book', 'author':'Andriy Burkov'}
    return [book1, book2, book3]


def search(request):
    if request.method == "POST":
        string = request.POST.get('keyword').lower()
        isTitle = request.POST.get('option1')
        isAuthor = request.POST.get('option2')
        # now filter
        books = __getBooksList()
        newBooks = []
        for item in books:
            contained = False
            if isTitle and string in item['title'].lower(): contained = True
            if not contained and isAuthor and string in item['author'].lower(): contained = True

            if contained: newBooks.append(item)
        return render(request, 'bookmodule/bookList.html', {'books':newBooks})

    return render(request, 'bookmodule/search.html')


def simple_query(request):
    mybooks = Book.objects.filter(title__icontains='and')
    return render(request, 'bookmodule/bookList.html', {'books': mybooks})

def complex_query(request):
    mybooks = Book.objects.filter(author__isnull=False) \
                          .filter(title__icontains='and') \
                          .filter(edition__gte=2) \
                          .exclude(price__lte=100)[:10]
    if len(mybooks) >= 1:
        return render(request, 'bookmodule/bookList.html', {'books': mybooks})
    else:
        return render(request, 'bookmodule/index.html')

#lab8
def lab8_task1(request):
    mybooks = Book.objects.filter(Q(price__lte=80))
    return render(request, 'bookmodule/lab8_books.html',
                  {'books': mybooks, 'title': 'Task 1: Books with price <= 80'})

def lab8_task2(request):
    mybooks = Book.objects.filter(
        Q(edition__gt=3) & (Q(title__icontains='qu') | Q(author__icontains='qu'))
    )
    return render(request, 'bookmodule/lab8_books.html',
                  {'books': mybooks, 'title': "Task 2: edition > 3 and 'qu' in title or author"})

def lab8_task3(request):
    mybooks = Book.objects.filter(
        ~Q(edition__gt=3) & (~Q(title__icontains='qu') | ~Q(author__icontains='qu'))
    )
    return render(request, 'bookmodule/lab8_books.html',
                  {'books': mybooks, 'title': "Task 3: edition <= 3 and no 'qu' in title or author"})

def lab8_task4(request):
    mybooks = Book.objects.all().order_by('title')
    return render(request, 'bookmodule/lab8_books.html',
                  {'books': mybooks, 'title': 'Task 4: Books ordered by title'})

def lab8_task5(request):
    stats = Book.objects.aggregate(
        count=Count('id'),
        total=Sum('price'),
        average=Avg('price'),
        maximum=Max('price'),
        minimum=Min('price'),
    )
    return render(request, 'bookmodule/lab8_task5.html', {'stats': stats})


def lab8_task7(request):
    cities = Address.objects.annotate(students_count=Count('student'))
    return render(request, 'bookmodule/lab8_task7.html', {'cities': cities})


#lab9
def lab9_task1(request):
    # total number of books in stock = sum of all quantities
    total = Book.objects.aggregate(total=Sum('quantity'))['total'] or 0
    books = list(Book.objects.all())
    for book in books:
        # transient field: it is NOT saved in the database
        if total > 0:
            book.availability = round(book.quantity * 100 / total, 2)
        else:
            book.availability = 0
    return render(request, 'bookmodule/lab9_task1.html',
                  {'books': books, 'total': total})


def lab9_task2(request):
    publishers = Publisher.objects.annotate(total_stock=Sum('book__quantity'))
    return render(request, 'bookmodule/lab9_task2.html', {'publishers': publishers})


def lab9_task3(request):
    oldest_book = Book.objects.filter(publisher=OuterRef('pk')).order_by('pubdate')
    publishers = Publisher.objects.annotate(
        oldest_title=Subquery(oldest_book.values('title')[:1]),
        oldest_date=Subquery(oldest_book.values('pubdate')[:1]),
    )
    return render(request, 'bookmodule/lab9_task3.html', {'publishers': publishers})


def lab9_task4(request):
    publishers = Publisher.objects.annotate(
        avg_price=Avg('book__price'),
        min_price=Min('book__price'),
        max_price=Max('book__price'),
    )
    return render(request, 'bookmodule/lab9_task4.html', {'publishers': publishers})


def lab9_task5(request):
    # "highly rated" = rating >= 4
    publishers = Publisher.objects.annotate(
        high_rated_count=Count('book', filter=Q(book__rating__gte=4)),
        high_rated_quantity=Sum('book__quantity', filter=Q(book__rating__gte=4)),
    )
    return render(request, 'bookmodule/lab9_task5.html', {'publishers': publishers})


def lab9_task6(request):
    publishers = Publisher.objects.annotate(
        books_count=Count(
            'book',
            filter=Q(book__price__gt=50) & Q(book__quantity__lt=5) & Q(book__quantity__gte=1),
        )
    )
    return render(request, 'bookmodule/lab9_task6.html', {'publishers': publishers})


#lab10 - Part 1: CRUD without Django forms
def lab10_p1_list(request):
    books = Book.objects.all().order_by('id')
    return render(request, 'bookmodule/lab10_p1_list.html', {'books': books})


def lab10_p1_add(request):
    if request.method == 'POST':
        try:
            Book.objects.create(
                title=request.POST.get('title', '').strip(),
                author=request.POST.get('author', '').strip(),
                price=float(request.POST.get('price') or 0),
                edition=int(request.POST.get('edition') or 1),
            )
            return redirect('books.lab10_p1_list')
        except ValueError:
            error = 'Price must be a number and edition must be a whole number.'
            return render(request, 'bookmodule/lab10_p1_form.html',
                          {'heading': 'Add a new book', 'values': request.POST, 'error': error})
    return render(request, 'bookmodule/lab10_p1_form.html',
                  {'heading': 'Add a new book', 'values': {}})


def lab10_p1_edit(request, id):
    book = get_object_or_404(Book, pk=id)
    if request.method == 'POST':
        try:
            book.title = request.POST.get('title', '').strip()
            book.author = request.POST.get('author', '').strip()
            book.price = float(request.POST.get('price') or 0)
            book.edition = int(request.POST.get('edition') or 1)
            book.save()
            return redirect('books.lab10_p1_list')
        except ValueError:
            error = 'Price must be a number and edition must be a whole number.'
            return render(request, 'bookmodule/lab10_p1_form.html',
                          {'heading': 'Edit book', 'values': request.POST, 'error': error})
    values = {'title': book.title, 'author': book.author,
              'price': book.price, 'edition': book.edition}
    return render(request, 'bookmodule/lab10_p1_form.html',
                  {'heading': 'Edit book', 'values': values})


def lab10_p1_delete(request, id):
    book = get_object_or_404(Book, pk=id)
    book.delete()
    return redirect('books.lab10_p1_list')


#lab10 - Part 2: CRUD with Django forms (validation)
def lab10_p2_list(request):
    books = Book.objects.all().order_by('id')
    return render(request, 'bookmodule/lab10_p2_list.html', {'books': books})


def lab10_p2_add(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('books.lab10_p2_list')
    else:
        form = BookForm()
    return render(request, 'bookmodule/lab10_p2_form.html',
                  {'form': form, 'heading': 'Add a new book'})


def lab10_p2_edit(request, id):
    book = get_object_or_404(Book, pk=id)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('books.lab10_p2_list')
    else:
        form = BookForm(instance=book)
    return render(request, 'bookmodule/lab10_p2_form.html',
                  {'form': form, 'heading': 'Edit book'})


def lab10_p2_delete(request, id):
    book = get_object_or_404(Book, pk=id)
    book.delete()
    return redirect('books.lab10_p2_list')
