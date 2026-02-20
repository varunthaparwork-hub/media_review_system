# Models Layer - Media Factory (Factory Pattern)

# If we did NOT use Factory Pattern:
# - CLI or service layer would contain:
#       if type == "movie":
#           obj = Movie(...)


from app.models.media import Movie , WebShow , Song

class MediaFactory:
    # If this was not static:
    # - We would need:
    #       factory = MediaFactory()
    #       factory.create_media(...)
    # - Which adds unnecessary object creation.
    @staticmethod #why static media because we dont have to create an factory object we just call MediaFactory.create_media(...)
    def create_media(media_type , title):
        media_type = media_type.lower()# 1. Normalize input to lowercase

        if media_type == "movie": # 2. Match type
            return Movie(title)# 3. Return corresponding object
        
        elif media_type == "show":
            return WebShow(title)
        
        elif media_type == "song":
            return Song(title)
        
        else:
            # If unsupported type provided
            raise ValueError("Invalid Media Type")