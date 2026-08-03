class AuthMessage:
    USER_REGISTERED = "User registered successfully."
    LOGIN_SUCCESS = "Login successful."
    INVALID_CREDENTIALS = "Invalid email or password."
    USER_NOT_FOUND = "User not found."
    EMAIL_ALREADY_EXISTS = "Email already registered."
    USER_INACTIVE = "User account is inactive."
    PASSWORD_CHANGED = "Password changed successfully."
    CURRENT_PASSWORD_INCORRECT = "Current password is incorrect."
    NEW_PASSWORD_SAME = "New password must be different from the current password."
    PERMISSION_DENIED = "You do not have permission to perform this action."

class SubscriptionMessage:
    SUBSCRIBED = "Subscription activated successfully."
    EXPIRED = "Subscription has expired."
    RENEWED = "Subscription renewed successfully."
    CANCELLED = "Subscription cancelled successfully."
    PLAN_NOT_FOUND = "Subscription plan not found."
    ALREADY_SUBSCRIBED = "You already have an active subscription."
    NO_ACTIVE_SUBSCRIPTION = "No active subscription found."

class PaymentMessage:

    PAYMENT_SUCCESS = "Payment completed successfully."
    PAYMENT_FAILED = "Payment failed."
    PAYMENT_REFUNDED = "Payment refunded successfully."
    PAYMENT_NOT_FOUND = "Payment not found."
    RETRY_SUCCESS = "Payment retried successfully."

class ApiKeyMessage:
    GENERATED = "API key generated successfully."
    REGENERATED = "API key regenerated successfully."
    REVOKED = "API key revoked successfully."
    ALREADY_EXISTS = "API key already exists."
    NOT_FOUND = "API key not found."
    INVALID = "Invalid API key."
    
class ContentMessage:
    NOT_FOUND = "Content not found."
    DELETED = "Content deleted successfully."
    
class CommonMessage:
    DELETED = "Deleted successfully."
    
class UserMessage:
    NOT_FOUND = "User not found."
    
class StreamingMessage:
    FILE_NOT_FOUND = "Content file not found."
    SUBSCRIPTION_REQUIRED = "Active subscription required."
    UPGRADE_REQUIRED = "Upgrade your subscription to access this content."
    SUBSCRIPTION_EXPIRED = "Your subscription has expired. Please renew to continue streaming."


    
class FavoriteMessage:
    ADDED = "Added to favorites."
    REMOVED = "Removed from favorites."
    ALREADY_EXISTS = "Content is already in favorites."
    NOT_FOUND = "Favorite not found."
    
class WatchHistoryMessage:
    RECORDED = "Watch history recorded successfully."
    CLEARED = "Watch history cleared successfully."
    NOT_FOUND = "Watch history not found."
    ALREADY_EXISTS = "Watch history already exists."
    
class ProfileMessage:

    PROFILE_NOT_FOUND = "Profile not found."
    PROFILE_UPDATED = "Profile updated successfully."
    AVATAR_UPDATED = "Avatar updated successfully."
    AVATAR_NOT_FOUND = "Avatar not found."