from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import requests
from datetime import datetime
from fastapi.responses import JSONResponse
import hashlib
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse


passwordhech = "75e80e0c695ba2a9724725871da2b470e177fd6f7210b555385f5c59524a40d3"

SERVER_URL = "http://194.113.35.248/api"

app = FastAPI()

# Подключаем статику и шаблоны
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def verify_admin(request: Request):
    # Проверяем, есть ли в куках наш секретный ключ
    if request.cookies.get("admin_session") != "secret_token_123":
        raise HTTPException(status_code=403, detail="Доступ запрещен")
    return True

# 1. Главная страница
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/vichet", response_class=HTMLResponse)
async def vichet_html(request: Request, auth: bool = Depends(verify_admin)):
    return templates.TemplateResponse(request=request, name="vichet.html")

@app.get("/add_komp", response_class=HTMLResponse)
async def add_komp(request: Request, auth: bool = Depends(verify_admin)):
    return templates.TemplateResponse(request=request, name="add_komp.html")

@app.get("/search", response_class=HTMLResponse)
async def search(request: Request, q: str = Form(default=""), auth: bool = Depends(verify_admin)):
    try:
        response = requests.get(f"{SERVER_URL}/get_waregouse")
        if response.status_code == 200:
            result = []
            for i in response.json():
                if q in i['Name'] or q in i['Category'] or q in i['Number']:
                    result.append(i)
            return templates.TemplateResponse(request=request, name="search.html",
                                                  context={"result": result})
        else:
            return f"error: {response.status_code}"
    except Exception as e:
        print(f"{e}")
        return "error"

@app.post("/searching", response_class=HTMLResponse)
async def searching(request: Request, q: str = Form(default=""), auth: bool = Depends(verify_admin)):
    try:
        response = requests.get(f"{SERVER_URL}/get_waregouse")
        if response.status_code == 200:
            result = []
            for i in response.json():
                if q in i['Name'] or q in i['Category'] or q in i['Number']:
                    result.append(i)
            return templates.TemplateResponse(request=request, name="search.html",
                                                context={"result": result})
        else:
            return f"error: {response.status_code}"
    except Exception as e:
        print(f"{e}")
        return "error"

@app.post("/passord", response_class=HTMLResponse)
async def password(request: Request, password: str = Form(...)):
    hash_object = hashlib.sha256(password.encode('utf-8'))
    hex_dig = hash_object.hexdigest()
    if hex_dig == passwordhech:
        response = RedirectResponse(url=f"/all", status_code=303)
        response.set_cookie(key="admin_session", value="secret_token_123", max_age=3600)
        return response

@app.get("/all", response_class=HTMLResponse)
async def all(request: Request, auth: bool = Depends(verify_admin)):
    return admin_panel(request)

@app.get("/gorizont", response_class=HTMLResponse)
async def gorizont(request: Request, auth: bool = Depends(verify_admin)):
    return get_not_all("ГОРИЗОНТАЛЬНЫЕ ЖАЛЮЗИ", request)

@app.get("/vertical", response_class=HTMLResponse)
async def vertical(request: Request, auth: bool = Depends(verify_admin)):
    return get_not_all("ВЕРТИКАЛЬНЫЕ ЖАЛЮЗИ", request)

@app.get("/uni", response_class=HTMLResponse)
async def uni(request: Request, auth: bool = Depends(verify_admin)):
    return get_not_all("РУЛОННЫЕ ШТОРЫ UNI", request)

@app.get("/mg", response_class=HTMLResponse)
async def mg(request: Request, auth: bool = Depends(verify_admin)):
    return get_not_all("РУЛОННЫЕ ШТОРЫ MG", request)

@app.get("/mini", response_class=HTMLResponse)
async def mini(request: Request, auth: bool = Depends(verify_admin)):
    return get_not_all("РУЛОННЫЕ ШТОРЫ MINI", request)

@app.get("/benthin", response_class=HTMLResponse)
async def benthin(request: Request, auth: bool = Depends(verify_admin)):
    return get_not_all("BENTHIN", request)

@app.get("/delete_ord/{item_id}", response_class=HTMLResponse)
async def del_ord(
    request: Request,
    item_id: int, auth: bool = Depends(verify_admin)
):
    return templates.TemplateResponse(request=request, name="try_del.html", context={"order": item_id})

@app.get("/delete_order/{item_id}", response_class=HTMLResponse)
async def delete_order(
    request: Request,
    item_id: int, auth: bool = Depends(verify_admin)
):
    try:
        response = requests.get(f"{SERVER_URL}/delete?id={item_id}")
        if response.status_code == 200:
            return admin_panel(request)
    except requests.exceptions.RequestException as e:
        return

@app.post("/vichet_func", response_class=HTMLResponse)
async def vichet_func(
    request: Request,
    weight: int = Form(...),
    height: int = Form(...),
    service: str = Form(...), auth: bool = Depends(verify_admin)
):
    vichet_list = {'vertical' : "verdef", "gorizont" : "gordef", "MINI": "defmini", "BENTHIN": "", "UNI R":"defuniR", "UNI L":"defuniL"}
    for item, value in vichet_list.items():
        if item == service:
            result = vichet_for_server(value, height, weight, request)
            return templates.TemplateResponse(request=request, name="vichet.html", context={"result": result})

def vichet_for_server(service, height, weight, request):
    try:
        result1 = ""
        response = requests.get(f"{SERVER_URL}/{service}?height={height}&wight={weight}")
        if response.status_code == 200:
            try:
                data = response.text.split(":")
                result = data[1]
                if data[0] == "error db":
                    result1=f"{result}"
                else:
                    result1 = "успешное вычитание"
            except:
                result1="успешное вычитания"
        print(result1)
        return result1
    except requests.exceptions.RequestException as e:
        print(e)
        return


def admin_panel(request):
    try:
        response = requests.get(f"{SERVER_URL}/get_waregouse")
        if response.status_code == 200:
            result = response.json()
            return templates.TemplateResponse(request=request, name="admin.html", context={"result": result, "name" : "весь склад комплеткации"})
        else:
            return f"error: {response.status_code}"
    except Exception as e:
        print(f"Ошибка: {e}")
        return "error"

@app.get("/try_up/{item_id}", response_class=HTMLResponse)
async def edit_form(
    request: Request,
    item_id: int, auth: bool = Depends(verify_admin)
):
    return templates.TemplateResponse(request=request, name="try_update.html", context={"order": item_id})

@app.post("/edit/{item_id}", response_class=HTMLResponse)
async def edit_form(
    request: Request,
    item_id: int,
    amount: int = Form(...), auth: bool = Depends(verify_admin)
):
    try:
        print("umbulichkla delau")
        response = requests.get(f"{SERVER_URL}/update?id={item_id}&quantity={amount}")
        if response.status_code == 200:
            print("umbulichkla")
            return RedirectResponse(url=f"/all", status_code=303)
        else:
            return f"error: {response.status_code}/{response.text}"
    except requests.exceptions.RequestException as e:
        print(e)
        return

@app.post("/add_komp_def", response_class=HTMLResponse)
async def edit_form(
    request: Request,
    name: str = Form(...), category: str = Form(...),number: str = Form(...),quantity: int = Form(...), auth: bool = Depends(verify_admin)
):
    try:
        print("umbulichkla delau")
        response = requests.get(f"{SERVER_URL}/add_warehouse?name={name}&category={category}&number={number}&quantity={quantity}")
        if response.status_code == 200:
            print("umbulichkla")
            return RedirectResponse(url=f"/all", status_code=303)
        else:
            return f"error: {response.status_code}/{response.text}"
    except requests.exceptions.RequestException as e:
        print(e)
        return


def get_not_all(name, request):
    try:
        response = requests.get(f"{SERVER_URL}/get_waregouse")
        if response.status_code == 200:
            result = []
            for i in response.json():
                if i['Category'] == name:
                    result.append(i)
            return templates.TemplateResponse(request=request, name="admin.html", context={"result": result, "name": name})
        else:
            return f"error: {response.status_code}"
    except:
        return "error"
