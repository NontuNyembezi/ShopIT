"""Handle API requests for stores, products and vendor reviews."""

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


# Allow an authenticated vendor to create a new store.
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_create_store(request):
    """Create a store belonging to the authenticated vendor.

    Accepts store details through a POST request. The authenticated user
    must belong to the Vendors group. The user is automatically assigned
    as the store owner.

    Args:
        request (Request): The API request containing the submitted store data
            and the authenticated user's information.

    Returns:
        Response: The created store with HTTP 201, validation errors with
            HTTP 400, or an access-denied response with HTTP 403.
    """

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
    """Retrieve products from a store or add a product to that store.

    GET requests return active products and are available to all users.
    POST requests require an authenticated vendor who owns the requested
    store. Product data is validated before the product is saved.

    Args:
        request (Request): The API request containing the HTTP method,
            authenticated user and submitted product data, if applicable.
        store_id (int): The ID of the store whose products are requested
            or to which a product will be added.

    Returns:
        Response: Product data with HTTP 200 for successful retrieval,
            or the created product with HTTP 201. Invalid data returns
            HTTP 400, unauthorised modifications return HTTP 403, and
            a store that does not exist returns HTTP 404.
    """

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
    """Retrieve all stores belonging to a specified vendor.

    The requested user must exist and belong to the Vendors group.
    This endpoint allows users to retrieve the stores associated with
    a vendor.

    Args:
        request (Request): The API GET request.
        vendor_id (int): The ID of the vendor whose stores are requested.

    Returns:
        Response: The vendor's stores with HTTP 200, or HTTP 404 if the
            specified user does not exist or is not a vendor.
    """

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
    """Retrieve reviews for products belonging to the authenticated vendor.

    Only authenticated users in the Vendors group can access this endpoint.
    The returned reviews are restricted to products in stores owned by
    the requesting vendor. Associated vendor responses are included.

    Args:
        request (Request): The API GET request containing the authenticated
            vendor's user information.

    Returns:
        Response: The vendor's product reviews with HTTP 200, or an
            access-denied response with HTTP 403 if the user is not a vendor.
    """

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
