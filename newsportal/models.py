from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum
from razdel import tokenize
import os
import random



class Author(models.Model):
    full_name = models.CharField()
    age = models.IntegerField(blank=True)
    email = models.CharField(blank=True)
    rating = models.FloatField(default = 0.0)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    
    def update_rating(self):
        self_posts = self.posts.all()
        rate_self_posts = sum(q.rating for q in self_posts) * 3
        self_comments = self.user.comments.all()
        rate_self_comments = sum(q.rating for q in self_comments)
        rate_comments_self_posts = sum( [sum (l.rating for l in q.comments.all()) for q in self_posts])

        self.rating =  rate_self_posts + rate_self_comments + rate_comments_self_posts
        
        
        ''' суммарный рейтинг каждой статьи автора умножается на 3;
        суммарный рейтинг всех комментариев автора;
        суммарный рейтинг всех комментариев к статьям автора.'''


class Category(models.Model):
    name = models.CharField(unique = True)
    '''спорт, политика, образование, юмор, новости'''

class TextFromFile(models.Model):
    
    content = models.TextField() # Текст статьи/новости
    created_at = models.DateTimeField(auto_now_add = True)
    rating = models.IntegerField(default = 0)
    file_name = models.CharField()


    class Meta:
        abstract = True  # Указываем, что это абстрактный класс

    def like(self):
        self.rating += 1
        pass

    def dislike(self):
        pass
        self.rating -= 1

    
    def save(self, *args, **kwargs):
        # Читаем файл с диска (или из временного хранилища, если это загруженный файл)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        path_file = os.path.join(current_dir, 'examples', self.file_name)
        
        with open(path_file, 'r', encoding='utf-8') as f:
            text_ = f.read()
            #res = self.get_content(text_ = text_)
            res = text_
            if self.__class__.__name__ == 'Post': # если вызывающий класс - Post, первая строка - это заголовок
                self.title = res.split('\n')[0]
                #res_1 = res.split(self.title )[1]
                res_1 = res[len(self.title) + 1:]
                
            else:
                res_1 = res
                

            #self.content =[tokenize(q) for q in res_1]
        self.content = res_1

        super().save(*args, **kwargs)

    def get_content(self, text_ = None):
        
        text_ = [q for q in text_.split('\n') if q]
        return text_



class Post(TextFromFile):

    title =  models.CharField() # Заголовок
    type_choices = ( (1, 'Новость'), (2, 'Статья') )
    type = models.IntegerField(choices=type_choices, default=1)
    author = models.ForeignKey(Author, on_delete = models.CASCADE, related_name = 'posts')
    category = models.ManyToManyField(Category, through = 'PostCategory')
    
    
    def preview(self):

        res = (' '.join(self.content))[:124]
        return f"{res}..."
    
class Comment(TextFromFile):
   
    post = models.ForeignKey(Post, on_delete = models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete = models.CASCADE, related_name='comments')
    

class PostCategory(models.Model):
    post = models.ForeignKey(Post, on_delete = models.CASCADE)
    category = models.ForeignKey(Category, on_delete = models.CASCADE)
    


class TestScript(models.Model):
    
   
    def clear_data(self):
        PostCategory.objects.all().delete()
        Post.objects.all().delete()
        Comment.objects.all().delete()
        Category.objects.all().delete()
        Author.objects.all().delete()
        User.objects.all().delete()


    def random_like_dislike(self, cls_name = None, n = 10, random_choice_list = ['dislike', 'like', 'like', 'like'] ):
        class_dict = {'Post': Post, 'Comment': Comment}
        model_ = class_dict[cls_name]
        model_list = [q for q in model_.objects.all()]
        len_ = len(model_list)
                    
        for i in range(n):
            index_ = random.randint(0,len_ - 1)
            instance = model_list[index_]
                        
            method_name = random.choice(random_choice_list)
            method_to_call = getattr(instance, method_name)
            method_to_call()

            instance.save()

    def update_rating_all(self):
        for instance in Author.objects.all().iterator():
            instance.update_rating()
            instance.save()        

    def start_test(self):
        
        try:
            self.clear_data()
        except Exception as e:
            print (f"{e}")

        
        #Создать двух пользователей (с помощью метода User.objects.create_user('username')).
        user_1 = User.objects.create_user(username = "Alexander")
        user_2 = User.objects.create_user(username = "Lisa")

        # Пользователи - авторы комментариев
        user_3 = User.objects.create_user(username = "blik13")
        user_4 = User.objects.create_user(username = "rPman")
        user_5 = User.objects.create_user(username = "dTi")

        #2.Создать два объекта модели Author, связанные с пользователями.
        author_1 = Author.objects.create(full_name = "AlexFree", age = 53, user = user_1)
        author_2 = Author.objects.create(full_name = "LizzieSimpson", age = 45, user = user_2)

        #3.Добавить 4 категории в модель Category.
        ctg_1 = Category.objects.create(name = "Экономика")
        ctg_2 = Category.objects.create(name = "Бизнес")
        ctg_3 = Category.objects.create(name = "Здоровье")
        ctg_4 = Category.objects.create(name = "Информационные технологии")

        #4.Добавить 2 статьи и 1 новость.
        text_1 = Post.objects.create(type = 2, author = author_1, file_name = "text_1.txt")
        text_2 = Post.objects.create(type = 1, author = author_2, file_name = "text_2.txt")
        text_3 = Post.objects.create(type = 2, author = author_1, file_name = "text_3.txt")

        #5.Присвоить им категории (как минимум в одной статье/новости должно быть не меньше 2 категорий).
        PostCategory.objects.create(post = text_1, category = ctg_3)
        PostCategory.objects.create(post = text_2, category = ctg_1)
        PostCategory.objects.create(post = text_2, category = ctg_2)
        PostCategory.objects.create(post = text_3, category = ctg_4)

        #6.Создать как минимум 4 комментария к разным объектам модели Post (в каждом объекте должен быть как минимум один комментарий).
        comt_1 = Comment.objects.create(file_name = "comment_1.txt", post = text_3, user = user_3)
        comt_2 = Comment.objects.create(file_name = "comment_2.txt", post = text_2, user = user_4)
        comt_3 = Comment.objects.create(file_name = "comment_3.txt", post = text_2, user = user_5)
        comt_4 = Comment.objects.create(file_name = "comment_4.txt", post = text_1, user = user_1)

        if False:
            #7.Применяя функции like() и dislike() к статьям/новостям и комментариям, скорректировать рейтинги этих объектов.
            # Ставим случайные лайк/дизлайк постам
            self.random_like_dislike(cls_name = 'Post', n = 10, random_choice_list = ['dislike', 'like', 'like', 'like'] )
            # Ставим случайные лайк/дизлайк комментариям
            self.random_like_dislike(cls_name = 'Comment', n = 20, random_choice_list = ['dislike', 'like', 'like', ] )


            #8.Обновить рейтинги пользователей.
            self.update_rating_all(self)


            #9.Вывести username и рейтинг лучшего пользователя (применяя сортировку и возвращая поля первого объекта).
            author_max = Author.objects.order_by('-rating').first()
            print(f"Пользователь с макс. рейтингом - {author_max.user.username}, рейтинг - {author_max.rating}")

            #9.Вывести дату добавления, username автора, рейтинг, заголовок и превью лучшей статьи, основываясь на лайках/дислайках к этой статье.
            post_max = Post.objects.order_by('-rating').first()
            print (f"Пост с максимальным рейтингом")
            print(f"дата {post_max.created_at},добавил {post_max.author.user.username}, рейтинг {post_max.rating}\n")
            print(f"'{post_max.title}'\n")
            print(f"{post_max.preview()}")

            #10.Вывести все комментарии (дата, пользователь, рейтинг, текст) к этой статье.
            cmt_list = [f"дата: {q.created_at}, добавил {q.user.username},\ рейтинг {q.rating}\n\
                        {q.content}" for q  in post_max.comments.all()]
            
            print(f"Комментарии к посту :")
            print('\n'.join(cmt_list))


        


    