"""Provide helper functions for retrieving sample data from JSONPlaceholder."""

import requests


def get_posts(user_id=None):
    """Retrieve sample posts from the JSONPlaceholder /posts endpoint.

    Sends a GET request to the external API and extracts the post ID, title,
    body and user ID from each returned record. Results can optionally be
    filtered by a specific user ID.

    Args:
        user_id (int, optional): The ID of the sample user whose posts
            should be retrieved. If omitted, posts from all users are returned.

    Returns:
        list[dict]: A list of dictionaries containing the ID, title, body
            and user ID of each post. Returns an empty list if the request
            fails.

    Raises:
        No exceptions are raised by this function for HTTP request failures.
        Requests-related exceptions are caught and an empty list is returned.
    """

    # Store the external API endpoint.
    url = "https://jsonplaceholder.typicode.com/posts"

    # Query parameters for results filtering.
    params = {}

    # Only add the userId parameter when a specific user ID is supplied.
    if user_id is not None:
        params["userId"] = user_id

    try:
        # Send an HTTP GET request to the external REST API.
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        # Raise an exception if the API returns an unsuccessful status code.
        response.raise_for_status()

        # Convert the JSON response into Python data.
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

    # Print the error and return an empty list so the view can display
    # its fallback message.
    except requests.RequestException as error:
        print(f"Unable to retrieve posts: {error}")
        return []
