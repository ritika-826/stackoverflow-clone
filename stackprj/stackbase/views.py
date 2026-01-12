from django.db import models
from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DeleteView, CreateView, UpdateView, DetailView
from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin
from .models import Question, Comment
from .forms import CommentForm
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponseRedirect




def home(request):
    return render(request, 'home.html')

def base(request):
    return render(request, 'base.html')

# CRUD Function
def like_view(request, pk):
    post = get_object_or_404(Question, id=request.POST.get('question_id'))
    liked = False
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    return HttpResponseRedirect(reverse('stackbase:question_detail', args=[str(pk)]))


class QuestionListView(ListView):
    model = Question
    context_object_name = 'questions'
    ordering = ['-date_posted']
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        search_input = self.request.GET.get('search-area') or ""
        if search_input:
            context['questions'] = context['questions'].filter(title__icontains = search_input)
            context['search_input'] = search_input
        return context
   

class QuestionDetailView(DetailView):
    model = Question 
    def get_context_data(self, *args, **kwargs):
        context = super(QuestionDetailView, self).get_context_data()
        something = get_object_or_404(Question, id=self.kwargs['pk'])
        total_likes = something.total_likes()
        liked = False
        if something.likes.filter(id=self.request.user.id).exists():
            liked = True

        context['total_likes'] = total_likes
        context['liked'] = liked
        return context

   

class QuestionCreateView(LoginRequiredMixin, CreateView):
    model = Question
    fields = ['title', 'content']
    context_object_name =  'question'

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class QuestionUpdateView(LoginRequiredMixin, UpdateView):
    model = Question
    fields = ['title', 'content']

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def test_func(self):
        questions = self.get_object()
        if self.request.user == questions.user:
            return True
        else:
         return False

class QuestionDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Question
    template_name = 'stackbase/question_confirm_delete.html'
    success_url = reverse_lazy('stackbase:question_list')  # CORRECT URL

    def test_func(self):
        question = self.get_object()
        return self.request.user == question.user


class CommentDetailView(CreateView):
    model = Comment
    form_class = CommentForm
    template_name = 'stackbase/question_detail.html'
    
    def form_valid(self, form):
        form.instance.question_id = self.kwargs['pk']
        return super().form_valid(form)
    success_url = reverse_lazy('stackbase:question_detail')
class AddCommentView(CreateView):
    model = Comment
    form_class = CommentForm
    template_name = 'stackbase/question_answer.html'

    def form_valid(self, form):
        form.instance.question_id = self.kwargs['pk']
        form.save()
        return redirect('stackbase:question_detail', pk=self.kwargs['pk'])


from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from openai import OpenAI
from django.conf import settings
import json

# Configure client with optional base_url for DeepSeek/OpenRouter
client = OpenAI(
    api_key=settings.OPENAI_API_KEY,
    base_url=getattr(settings, "DEESEEK_BASE_URL", None)
)

@csrf_exempt
def ai_suggest(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            title = data.get("question", "").strip()
            if not title:
                return JsonResponse({"suggestions": []})

            prompt = f"Suggest 3 similar programming or tech-related questions for: {title}"

            response = client.chat.completions.create(
                model="deepseek/deepseek-chat-v3.1",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=300
            )

            # ✅ Correct attribute access
            suggestions_text = response.choices[0].message.content
            suggestions = [
                s.strip("-•* \n")
                for s in suggestions_text.split("\n")
                if s.strip()
            ]

            return JsonResponse({"suggestions": suggestions})

        except Exception as e:
            import traceback
            traceback.print_exc()
            return JsonResponse({"suggestions": ["AI suggestion error."], "error": str(e)}, status=500)

    return JsonResponse({"error": "POST only"}, status=400)
