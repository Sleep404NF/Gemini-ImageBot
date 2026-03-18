from fastapi import FastAPI, HTTPException
import google.generativeai as genai
import asyncio
import requests

# 웹 서버 생성
app = FastAPI(title="이미지 챗봇 API")

# 제미나이 API 설정
GEMINI_API_KEY = "AIzaSyDz-sIKA6HzBWD_AEdZ1yRVixb8E0Nf9aQ"
genai.configure(api_key=GEMINI_API_KEY)

# 테스트 주소
@app.get('/')
def read_root():
  return {"message": "서버가 실행중입니다..."}

# 프롬프트 주소
@app.post('/chat')
async def chat_bot(user_message: str):
  try:
    model= genai.GenerativeModel('gemini-2.5-flash')
    prompt= f"""너는 전 세계에서 가장 유명하고 실력 있는 애니메이션 일러스트레이터야.
        사용자의 요청을 바탕으로, 이미지 생성 AI가 완벽한 애니메이션 풍 이미지를 그릴 수 있도록 상세한 영어 프롬프트를 작성해줘.
        
        [규칙]
        1. 결과물은 반드시 쉼표(,)로 구분된 영어 키워드 형태로 작성할 것.
        2. 고품질의 애니메이션 일러스트를 위해 다음 키워드들을 프롬프트 맨 앞에 기본적으로 포함시킬 것: 
          'masterpiece, best quality, ultra-detailed, highres, anime illustration style, vibrant colors'
        3. 사용자의 요청을 분석해서 캐릭터의 외모, 옷차림, 배경, 조명 등을 아주 세밀하게 묘사하는 키워드를 추가할 것.
        4. 다른 군더더기 말(예: "네, 작성해 드리겠습니다" 등)은 절대 하지 말고 오직 영어 프롬프트만 출력할 것.

        사용자의 요청: {user_message}
        """
    
    response = await asyncio.wait_for(
            model.generate_content_async(prompt),
            timeout=10.0
        )
    refined_prompt = response.text.strip()

    # 결과 반환
    return {
      "message" : "프롬프트가 성공적으로 생성되었습니다!",
      "original_msg": user_message,
      "refined_prompt" : refined_prompt
    }
  



  except asyncio.TimeoutError as LONG_OVER_TIMEOUT :
    raise HTTPException(status_code=504, detail="요청시간이 초과되었습니다.")

  except Exception as NO_YOU_CANT :
    raise HTTPException(status_code=500, detail=f"제미나이 API에 오류가 발생했습니다.: {str(NO_YOU_CANT)}")
  
# ComfyUI 서버 주소
COMFYUI_URL = 'http://127.0.0.1:8188'

@app.post('/generate')
async def create_image(prompt: str):
  """
  제미나이에서 생성한 프롬프트로 이미지를 생성합니다.
  """

  prompt_workflow ={
    "3": {
      "class-type" : "KSampler",
    }
  }