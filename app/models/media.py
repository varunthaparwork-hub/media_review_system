# Why create a base Media class?
# - All media types share common property → title
# - Enforces a consistent interface
# - Allows Factory Pattern to work cleanly
class Media:

    # All media share a common property -> Title
    def __init__(self , title):
        self.title = title

    # Forcing subclass to implement get_type()
    def get_type(self):
        raise NotImplementedError("SubClass must implement this method")


class Movie(Media):
    def get_type(self):
        return "movie"
    
class WebShow(Media):
    def get_type(self):
        return "show"

class Song(Media):
    def get_type(self):
        return "song"
