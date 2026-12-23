from django.shortcuts import get_object_or_404
from rest_framework.decorators import (
    api_view,
    permission_classes,
    parser_classes,
)
from rest_framework.permissions import (
    IsAuthenticated,
    IsAuthenticatedOrReadOnly
)
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
from .models import Store, Review
from .serializers import StoreSerializer, ProductSerializer, ReviewSerializer
from django.contrib.auth import get_user_model


# Allow an authenticated vendor to create a new store
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_create_store(request):

    # Check whether the authenticated user is a vendor.
    if not request.user.groups.filter(name="Vendors").exists():
        return Response(
            {"error": "Only vendors can create stores."},
            status=status.HTTP_403_FORBIDDEN
        )

    # Validate the submitted store information.
    serializer = StoreSerializer(data=request.data)

    if serializer.is_valid():
        # Automatically assign the logged-in user as the owner.
        store = serializer.save(owner=request.user)

        return Response(
            StoreSerializer(store).data,
            status=status.HTTP_201_CREATED
        )

    # Return validation errors if the submitted data is invalid.
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
@parser_classes([JSONParser, MultiPartParser, FormParser])
def api_store_products(request, store_id):

    # Retrieve the requested store.
    # Return 404 if the store does not exist.
    store = get_object_or_404(Store, id=store_id)

    # Handle GET requests: retrieve active products in this store.
    if request.method == 'GET':

        products = store.products.filter(is_active=True)

        # Convert the product records into JSON-compatible data.
        serializer = ProductSerializer(products, many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    # Handle POST requests: only authenticated vendors may add products.
    if request.method == 'POST':

        # Check whether the authenticated user belongs to the Vendors group.
        if not request.user.groups.filter(name="Vendors").exists():
            return Response(
                {"error": "Only vendors can add products."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Confirm that the requested store belongs to the logged-in vendor.
        if store.owner != request.user:
            return Response(
                {"error": "You can only add products to your own stores."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Validate the product information submitted by the vendor.
        serializer = ProductSerializer(data=request.data)

        if serializer.is_valid():

            # Automatically associate the product with the verified store.
            product = serializer.save(store=store)

            return Response(
                ProductSerializer(product).data,
                status=status.HTTP_201_CREATED
            )

        # Return validation errors if the submitted information is invalid.
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
def api_vendor_stores(request, vendor_id):

    # Retrieve the requested user, but only if they belong to the Vendors
    # group. Return 404 if the user does not exist or is not a vendor.
    vendor = get_object_or_404(
        get_user_model(),
        id=vendor_id,
        groups__name="Vendors"
    )

    # Retrieve all stores belonging to this vendor.
    stores = Store.objects.filter(owner=vendor)

    # Convert the store records into JSON-compatible data.
    serializer = StoreSerializer(stores, many=True)

    # Return the vendor's stores as a JSON response.
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_vendor_reviews(request):

    # Check whether the authenticated user belongs to the Vendors group.
    if not request.user.groups.filter(name="Vendors").exists():
        return Response(
            {"error": "Only vendors can retrieve vendor reviews."},
            status=status.HTTP_403_FORBIDDEN
        )

    # Retrieve reviews for products belonging to stores owned by this vendor.
    # This prevents vendors from accessing reviews belonging to other vendors.
    reviews = Review.objects.filter(
        product__store__owner=request.user
    ).select_related(
        "customer",
        "product",
        "product__store"
    )

    # Convert the review records into JSON-compatible data.
    serializer = ReviewSerializer(reviews, many=True)

    # Return the vendor's reviews.
    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )
