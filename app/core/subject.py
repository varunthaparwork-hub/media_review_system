# Core Layer - Subject (Observer Pattern)
# This file implements the "Subject" part of the Observer Pattern.

# This class acts as the event dispatcher.
class MediaSubject:


    # Initialize the list of observers.
    # Each time a review event happens,
    # we create a new MediaSubject instance.
    
    def __init__(self):
        self._observers = []

    # Purpose:
    # Register an observer to receive notifications.
    #
    # Example:
    # subject.attach(NotificationObserver(user_id))
    #
    # If this method didn't exist:
    # - We couldn't dynamically register subscribers
    def attach(self, observer):
        self._observers.append(observer)


    # detach(observer)
    
    # Purpose:
    # Remove an observer from the notification list.
    #
    # Useful if:
    # - User unsubscribes
    # - We dynamically change observers
    #
    # Currently not heavily used
    def detach(self, observer):
        self._observers.remove(observer)


    # notify(message)

    # Purpose:
    # Notify all attached observers about an event.
    #
    # How it works:
    # - Loops through each observer
    # - Calls observer.update(message)
    #
    # This is the key part of Observer Pattern.
    # Subject does NOT know:
    # - How notification is stored
    # - Whether it sends email
    # - Whether it pushes to Redis
    #
    # It only triggers update().
    #
    # This ensures loose coupling.

    def notify(self, message):
        for observer in self._observers:
            observer.update(message)
