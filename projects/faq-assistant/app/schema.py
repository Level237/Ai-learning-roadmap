from pydantic import BaseModel, Field,model_validator
from typing import Literal,Self
class FAQResponse(BaseModel):
    question: str = Field(description="La question posée par l'utilisateur")
    answer: str = Field(description="La réponse trouvée dans la FAQ")
    confidence: float = Field(ge=0, le=1, description="Score de confiance entre 0 et 1")
    category: str = Field(description="Catégorie de la question")
    source: str = Field(description="Source de la réponse")
    needs_human: bool = Field(
    description="True si la question ne peut pas être traitée automatiquement"
    )
    human_reason: Literal["missing_info","out_of_scope","security_alert"] | None = None
    
    @model_validator(mode="after")
    def checkValidationHuman(self)->Self:
        if self.needs_human and self.human_reason is None:
            raise ValueError("Impossible")
        
        return self

class QuestionRequest(BaseModel):
    question: str = Field(description="La question posée par l'utilisateur")