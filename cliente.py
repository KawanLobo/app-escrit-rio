class Cliente:
    def __init__(
        self,
        nome,
        cpf="",
        rg="",
        telefone="",
        whatsapp="",
        email="",
        cep="",
        endereco="",
        numero="",
        bairro="",
        cidade="",
        estado="",
        status_processo="",
        observacoes="",
        numero_processo=None,
        tem_processo=1,
    ):
        self.nome             = nome
        self.cpf              = cpf
        self.rg               = rg
        self.telefone         = telefone
        self.whatsapp         = whatsapp
        self.email            = email
        self.cep              = cep
        self.endereco         = endereco
        self.numero           = numero
        self.bairro           = bairro
        self.cidade           = cidade
        self.estado           = estado
        self.status_processo  = status_processo
        self.observacoes      = observacoes
        self.numero_processo  = numero_processo
        self.tem_processo     = tem_processo
