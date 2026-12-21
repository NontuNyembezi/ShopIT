class Cart:
    def __init__(self, request):
        self.session = request.session

        cart = self.session.get("cart")

        if cart is None:
            cart = {}
            self.session["cart"] = cart

        self.cart = cart

    def add(self, product, quantity=1):
        product_id = str(product.id)

        if product_id not in self.cart:
            self.cart[product_id] = 0

        self.cart[product_id] = min(
            self.cart[product_id] + quantity,
            99
        )

        self.save()

    def update(self, product, quantity):
        product_id = str(product.id)

        self.cart[product_id] = quantity

        self.save()

    def remove(self, product):
        product_id = str(product.id)

        if product_id in self.cart:
            del self.cart[product_id]

        self.save()

    # Saving the cart
    def save(self):
        self.session["cart"] = self.cart
        self.session.modified = True
