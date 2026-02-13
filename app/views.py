from django.shortcuts import render, redirect
from django.views import View
#from app import views
from .models import Customer, Product, Cart, OrderPlaced
from .forms import CustomerRegistrationForm, CustomerProfileForm
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import razorpay
from django.conf import settings
from .models import Payment



class ProductView(View):
 def get(self, request):
  topwears = Product.objects.filter(category='TW')
  bottomwears = Product.objects.filter(category='BW')
  mobiles = Product.objects.filter(category='M')
  return render(request, 'app/home.html', {'topwears':topwears,'bottomwears':bottomwears, 'mobiles':mobiles})

class ProductDetailView(View):
 def get(self, request, pk):
  product = Product.objects.get(pk=pk)
  item_already_in_cart = False
  if request.user.is_authenticated:
   item_already_in_cart = Cart.objects.filter(Q(product=product.
   id) & Q(user=request.user)).exists()
  return render(request, 'app/productdetail.html', {'product': product,
  'item_already_in_cart':item_already_in_cart})
 

@login_required
def add_to_cart(request):
 user=request.user
 product_id = request.GET.get('prod_id')
 product = Product.objects.get(id=product_id)
 Cart(user=user, product=product).save()
 return redirect('/cart')


@login_required
def show_cart(request):
 if request.user.is_authenticated:
  user = request.user
  cart = Cart.objects.filter(user=user)
  amount = 0.0
  shipping_amount = 70.0
  totalamount = 0.0
  cart_product = [p for p in Cart.objects.all() if p.user == user]
  #print(cart_product)
  if cart_product:
   for p in cart_product:
    tempamount = (p.quantity * p.product.discounted_price)
    amount += tempamount
    totalamount = amount + shipping_amount 
  return render(request, 'app/addtocart.html', {'carts':cart, 'totalamount': totalamount, 'amount':amount})
 else:
  return render(request, 'app/emptycart.html')
 
def plus_cart(request):
 if request.method == 'GET':
  prod_id = request.GET['prod_id']
  c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
  c.quantity+=1
  c.save()
  amount = 0.0
  shipping_amount = 70.0
  #total_amount = 0.0
  cart_product = [p for p in Cart.objects.all() if p.user == request.user]
  for p in cart_product:
    tempamount = (p.quantity * p.product.discounted_price)
    amount += tempamount
    totalamount = amount + shipping_amount

  data = {
     'quantity': c.quantity,
     'amount':amount,
     'totalamount': totalamount
    } 
  return JsonResponse(data)
 

def minus_cart(request):
 if request.method == 'GET':
  prod_id = request.GET['prod_id']
  c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
  c.quantity-=1
  c.save()
  amount = 0.0
  shipping_amount = 70.0
  #total_amount = 0.0
  cart_product = [p for p in Cart.objects.all() if p.user == request.user]
  for p in cart_product:
    tempamount = (p.quantity * p.product.discounted_price)
    amount += tempamount
    totalamount = amount + shipping_amount

  data = {
     'quantity': c.quantity,
     'amount':amount,
     'totalamount': totalamount 
    } 
  return JsonResponse(data)


def remove_cart(request):
 if request.method == 'GET':
  prod_id = request.GET['prod_id']
  c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
  c.delete()
  amount = 0.0
  shipping_amount = 70.0
  #total_amount = 0.0
  cart_product = [p for p in Cart.objects.all() if p.user == request.user]
  for p in cart_product:
    tempamount = (p.quantity * p.product.discounted_price)
    amount += tempamount
    totalamount = amount + shipping_amount

  data = {
     'amount':amount,
     'totalamount': totalamount 
    } 
  return JsonResponse(data)

def buy_now(request):
 return render(request, 'app/buynow.html')


def profile(request):
 return render(request, 'app/profile.html')
 


def address(request):
 add = Customer.objects.filter(user=request.user)
 return render(request, 'app/address.html', {'add':add,  'active':'btn-primary'})

@login_required
def orders(request):
 op = OrderPlaced.objects.filter(user=request.user)
 return render(request, 'app/orders.html', {'order_placed':op})

@login_required
def mobile(request, data=None):
 if data == None:
  mobiles = Product.objects.filter(category='M')
 elif data == 'Redmi' or data == 'Samsung':
  mobiles = Product.objects.filter(category='M').filter(brand=data)
 elif data == 'below':
  mobiles = Product.objects.filter(category='M').filter(discounted_price__lt= 20000.0)
 elif data == 'above':
  mobiles = Product.objects.filter(category='M').filter(discounted_price__gt= 20000.0)
 return render(request, 'app/mobile.html', {'mobiles':mobiles})

#thise is create i am self in chatgpt 
@login_required
def topwears(request, data=None):
    if data is None:
        topwears = Product.objects.filter(category='TW')
    elif data in ['Polo', 'Gucci']:  # Example brands, update as needed
        topwears = Product.objects.filter(category='TW', brand=data)
    elif data == 'below':
        topwears = Product.objects.filter(category='TW', discounted_price__lt=1000.0)
    elif data == 'above':
        topwears = Product.objects.filter(category='TW', discounted_price__gt=1000.0)
    return render(request, 'app/topwear.html', {'topwears': topwears})


@login_required
def bottomwears(request, data=None):
    if data is None:
        bottomwears = Product.objects.filter(category='BW')
    elif data in ['Denim', 'lee']:  # Example brands, update as needed
        bottomwears = Product.objects.filter(category='BW', brand=data)
    elif data == 'below':
        bottomwears = Product.objects.filter(category='BW', discounted_price__lt=500.0)
    elif data == 'above':
        bottomwears = Product.objects.filter(category='BW', discounted_price__gt=500.0)
    return render(request, 'app/bottomwear.html', {'bottomwears': bottomwears})


# of chatgpt  ends


class CustomerRegistrationView(View):
 def get(self, request):
  form = CustomerRegistrationForm()
  return render(request, 'app/customerregistration.html', {'form':form})
 def post(self, request):
  form = CustomerRegistrationForm(request.POST)
  if form.is_valid():
   messages.success(request, 'Congratulations !! Registered Succesfully')
   form.save()
  return render(request, 'app/customerregistration.html', {'form':form})
 
@login_required
def checkout(request):
 user = request.user
 add = Customer.objects.filter(user=user)
 cart_items = Cart.objects.filter(user=user)
 amount = 0.0
 shipping_amount = 70.0
 totalamount = 0.0
 cart_product = [p for p in Cart.objects.all() if p.user == request.user]
 if cart_product:
   for p in cart_product:
     tempamount = (p.quantity * p.product.discounted_price)
     amount += tempamount
   totalamount = amount + shipping_amount
   # Razorpay client
   client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
   payment = client.order.create({'amount': int(totalamount * 100), 'currency': 'INR', 'payment_capture': 1})

   # Save to Payment model
   pay = Payment(
     user=user,
     amount=totalamount,
     order_id=payment['id'],
     paid=False
   )
 pay.save()
   
 return render(request, 'app/checkout.html', 
{'add':add, 'totalamount':totalamount, 
 'cart_items':cart_items, 'order_id': payment['id'],
 'razorpay_merchant_id': settings.RAZORPAY_KEY_ID,
 'callback_url': '/paymentdone/'})

#def payment_done(request):
 #user =request.user
 #custid = request.GET.get('custid')    #custid is addres Button sellect both of any one Thise check html checkout,html-34-35line
 #customer = Customer.objects.get(id=custid)
 #cart = Cart.objects.filter(user=user)
 #for c in cart:
  #OrderPlaced(user=user, customer=customer, product=c.product, quantity=c.quantity).save()
  #c.delete()
 #return redirect("orders")
@csrf_exempt
def payment_done(request):
    if request.method == "POST":
        user = request.user
        razorpay_order_id = request.POST.get('razorpay_order_id')
        razorpay_payment_id = request.POST.get('razorpay_payment_id')

        # Update Payment model
        payment = Payment.objects.get(order_id=razorpay_order_id)
        payment.paid = True
        payment.payment_id = razorpay_payment_id
        payment.save()

        # Move cart to orders
        customer = Customer.objects.filter(user=user).first()
        cart = Cart.objects.filter(user=user)
        for c in cart:
            OrderPlaced(user=user, customer=customer, product=c.product, quantity=c.quantity).save()
            c.delete()

        return render(request, 'app/payment_sucess.html')  # ✅ success page
    return render(request, 'app/payment_failed.html')      # ❌ failure page


def login(request):
 return render(request, 'app/login.html')

@method_decorator(login_required, name='dispatch') 
class ProfileView(View):
 def get(self, request):
    form = CustomerProfileForm()
    return render(request, 'app/profile.html', {'form':form, 'active':'btn-primary'})
 

 def post(self, request):
  form = CustomerProfileForm(request.POST)
  if form.is_valid():
   usr = request.user
   name = form.cleaned_data['name']
   locality = form.cleaned_data['locality']
   city = form.cleaned_data['city']
   state = form.cleaned_data['state']
   zipcode = form.cleaned_data['zipcode']
   reg = Customer(user=usr, name=name, locality=locality, city=city, state=state, zipcode=zipcode)
   reg.save()
   messages.success(request, 'Congratulations!! Profile Updated Successfully')
  return render(request, 'app/profile.html', {'form':form, 'active':'btn-primary'})