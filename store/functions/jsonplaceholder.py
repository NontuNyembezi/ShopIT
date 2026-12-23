import requests


def get_posts(user_id=None):
    """
    Retrieve sample posts from the JSONPlaceholder /posts endpoint.

    Args:
        user_id (int, optional): Filter posts by a specific sample user ID.

    Returns:
        list: A list of simplified post dictionaries. Returns an empty list
        if the request fails.
    """

    # Store the external API endpoint.
    url = "https://jsonplaceholder.typicode.com/posts"

    # Query parameters for results filtering.
    params = {}

    # Only add the userId parameter when a specific user ID is supplied.
    if user_id is not None:
        params["userId"] = user_id

    try:
        # Send a HTTP GET request to the external REST API.
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        # Raise an exception if the API returns an unsuccessful status code.
        response.raise_for_status()

        # Convert JSON response into Python data.
        data = response.json()
        posts = []

        # Only extract the fields our Django application needs.
        for item in data:
            posts.append({
                "id": item["id"],
                "title": item["title"],
                "body": item["body"],
                "user_id": item["userId"]
            })

        return posts

    # Print the error, return an empty list.
    # display a fallback message.
    except requests.RequestException as error:
        print(f"Unable to retrieve posts: {error}")
        return []
