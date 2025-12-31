
from django.contrib import admin
from django.urls import path , include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
<<<<<<< HEAD
    path('auth/' , include('accounts.urls')) ,
=======
    path('calendy/' , include('calendy.urls'))
>>>>>>> 60b26e274a0da8b275ef57b0c42eee4ceb6eb971
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


