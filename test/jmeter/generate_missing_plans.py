import os
import html

MODULES = [
    {
        "id": "registro_cliente",
        "title": "Registro de Clientes",
        "comment_carga": "Prueba de CARGA: 50 usuarios, ramp-up 30s, 600s. Registro y validacion asincrona de clientes.",
        "comment_estres": "Prueba de ESTRÉS: 500 usuarios, ramp-up 10s, 300s. Concurrencia masiva en verificaciones y registro.",
        "comment_resistencia": "Prueba de RESISTENCIA: 30 usuarios, ramp-up 60s, 3600s. Estabilidad y control de duplicados en registros.",
        "use_random": True,
        "samplers": [
            {
                "name": "1. GET Vista Registro",
                "method": "GET",
                "path": "/auth/register",
                "body": None,
            },
            {
                "name": "2. POST Validar Email Unico",
                "method": "POST",
                "path": "/auth/check-unique",
                "body": '{"field": "email", "value": "client_${random_id}@transalca.test"}',
            },
            {
                "name": "3. POST Validar Cedula Unica",
                "method": "POST",
                "path": "/auth/check-unique",
                "body": '{"field": "cedula", "value": "V-${random_id}"}',
            },
            {
                "name": "4. POST Registrar Cliente",
                "method": "POST",
                "path": "/auth/do_register",
                "body": '{"nombre": "Cliente${random_id}", "apellido": "JMeter", "cedula": "V-${random_id}", "cedula_prefijo": "V", "telefono": "04141234567", "email": "client_${random_id}@transalca.test", "direccion": "Zona Test", "password": "Password123!", "confirm_password": "Password123!"}',
            },
        ],
    },
    {
        "id": "recuperacion_contrasena",
        "title": "Recuperacion de Contrasena",
        "comment_carga": "Prueba de CARGA: 50 usuarios, ramp-up 30s, 600s. Flujo de recuperacion, envio y reseteo de claves.",
        "comment_estres": "Prueba de ESTRÉS: 500 usuarios, ramp-up 10s, 300s. Presion sobre throttling de recuperacion y validacion de tokens.",
        "comment_resistencia": "Prueba de RESISTENCIA: 30 usuarios, ramp-up 60s, 3600s. Estabilidad del servicio de recuperacion prolongada.",
        "use_random": True,
        "samplers": [
            {
                "name": "1. GET Vista Recuperar",
                "method": "GET",
                "path": "/auth/recover",
                "body": None,
            },
            {
                "name": "2. POST Solicitar Recuperacion",
                "method": "POST",
                "path": "/auth/do_recover",
                "body": '{"email": "admin@transalca.com"}',
            },
            {
                "name": "3. GET Vista Reset Password",
                "method": "GET",
                "path": "/auth/reset?token=test_token_${random_id}",
                "body": None,
            },
            {
                "name": "4. POST Validar Token Reset",
                "method": "POST",
                "path": "/auth/do_reset",
                "body": '{"token": "test_token_${random_id}", "password": "Password123!", "confirm_password": "Password123!"}',
            },
        ],
    },
    {
        "id": "catalogo_cliente",
        "title": "Catalogo Cliente",
        "comment_carga": "Prueba de CARGA: 50 usuarios, ramp-up 30s, 600s. Exploracion y filtros del catalogo de repuestos y servicios.",
        "comment_estres": "Prueba de ESTRÉS: 500 usuarios, ramp-up 10s, 300s. Alta demanda de consultas concurrentes en catalogo y tasas.",
        "comment_resistencia": "Prueba de RESISTENCIA: 30 usuarios, ramp-up 60s, 3600s. Estabilidad de lecturas publicas en catalogo.",
        "use_random": False,
        "samplers": [
            {
                "name": "1. GET Vista Catalogo",
                "method": "GET",
                "path": "/client/catalog",
                "body": None,
            },
            {
                "name": "2. GET Listado Productos",
                "method": "GET",
                "path": "/api/products/",
                "body": None,
            },
            {
                "name": "3. GET Categorias Filtro",
                "method": "GET",
                "path": "/api/categories/",
                "body": None,
            },
            {
                "name": "4. GET Marcas Filtro",
                "method": "GET",
                "path": "/api/brands/",
                "body": None,
            },
            {
                "name": "5. GET Servicios Disponibles",
                "method": "GET",
                "path": "/api/services/",
                "body": None,
            },
            {
                "name": "6. GET Tasas de Precios",
                "method": "GET",
                "path": "/api/pricing/rates",
                "body": None,
            },
        ],
    },
    {
        "id": "home_cliente",
        "title": "Home y Portal Publico",
        "comment_carga": "Prueba de CARGA: 50 usuarios, ramp-up 30s, 600s. Acceso masivo a portal de bienvenida, sucursales y promociones.",
        "comment_estres": "Prueba de ESTRÉS: 500 usuarios, ramp-up 10s, 300s. Avalancha de visitas en landing page publica.",
        "comment_resistencia": "Prueba de RESISTENCIA: 30 usuarios, ramp-up 60s, 3600s. Estabilidad de trafico constante en portal de inicio.",
        "use_random": False,
        "samplers": [
            {
                "name": "1. GET Vista Home",
                "method": "GET",
                "path": "/client/home",
                "body": None,
            },
            {
                "name": "2. GET Promociones Activas",
                "method": "GET",
                "path": "/api/promotions/",
                "body": None,
            },
            {
                "name": "3. GET Sucursales",
                "method": "GET",
                "path": "/api/sucursales/",
                "body": None,
            },
            {
                "name": "4. GET Tasas Activas",
                "method": "GET",
                "path": "/api/pricing/rates/active",
                "body": None,
            },
        ],
    },
    {
        "id": "vehiculos_busqueda",
        "title": "Vehiculos Busqueda y Detalle",
        "comment_carga": "Prueba de CARGA: 50 usuarios, ramp-up 30s, 600s. Busqueda por query string, ficha tecnica y cauchos.",
        "comment_estres": "Prueba de ESTRÉS: 500 usuarios, ramp-up 10s, 300s. Concurrencia de busquedas de vehiculos y clientes asociados.",
        "comment_resistencia": "Prueba de RESISTENCIA: 30 usuarios, ramp-up 60s, 3600s. Resistencia en consultas intensivas de vehiculos.",
        "use_random": False,
        "login": True,
        "samplers": [
            {
                "name": "2. GET Listado Vehiculos",
                "method": "GET",
                "path": "/api/vehicles/",
                "body": None,
            },
            {
                "name": "3. GET Busqueda Vehiculos Query",
                "method": "GET",
                "path": "/api/vehicles/?q=AB123",
                "body": None,
            },
            {
                "name": "4. GET Detalle Vehiculo",
                "method": "GET",
                "path": "/api/vehicles/AB123CD",
                "body": None,
            },
            {
                "name": "5. GET Cauchos Vehiculo",
                "method": "GET",
                "path": "/api/vehicles/AB123CD/cauchos",
                "body": None,
            },
            {
                "name": "6. GET Historial KM Vehiculo",
                "method": "GET",
                "path": "/api/vehicles/AB123CD/km",
                "body": None,
            },
        ],
    },
    {
        "id": "bitacora_cliente",
        "title": "Bitacora del Cliente",
        "comment_carga": "Prueba de CARGA: 50 usuarios, ramp-up 30s, 600s. Consulta de bitacora, cambios de aceite y predicciones por cliente.",
        "comment_estres": "Prueba de ESTRÉS: 500 usuarios, ramp-up 10s, 300s. Carga concurrente de clientes consultando estado de sus vehiculos.",
        "comment_resistencia": "Prueba de RESISTENCIA: 30 usuarios, ramp-up 60s, 3600s. Verificacion de estabilidad en portal de historial tecnico.",
        "use_random": False,
        "login": True,
        "samplers": [
            {
                "name": "2. GET Vista Bitacora Cliente",
                "method": "GET",
                "path": "/client/vehicle_log",
                "body": None,
            },
            {
                "name": "3. GET Historial Vehiculo",
                "method": "GET",
                "path": "/api/vehicle-log/vehicle/AB123CD",
                "body": None,
            },
            {
                "name": "4. GET Cambios de Aceite",
                "method": "GET",
                "path": "/api/vehicle-log/oil-changes/AB123CD",
                "body": None,
            },
            {
                "name": "5. GET Predicciones del Cliente",
                "method": "GET",
                "path": "/api/vehicle-log/predictions/client/V-00000000",
                "body": None,
            },
        ],
    },
    {
        "id": "predicciones_batch",
        "title": "Ciclo de Predicciones Batch",
        "comment_carga": "Prueba de CARGA: 50 usuarios, ramp-up 30s, 600s. Evaluacion del proceso batch de predicciones preventivas.",
        "comment_estres": "Prueba de ESTRÉS: 500 usuarios, ramp-up 10s, 300s. Evaluacion de contencion de base de datos bajo calculos batch concurrentes.",
        "comment_resistencia": "Prueba de RESISTENCIA: 30 usuarios, ramp-up 60s, 3600s. Estabilidad y deteccion de bloqueos en ejecuciones periodicas.",
        "use_random": False,
        "login": True,
        "samplers": [
            {
                "name": "2. GET Consultar Predicciones",
                "method": "GET",
                "path": "/api/vehicle-log/predictions",
                "body": None,
            },
            {
                "name": "3. POST Ejecutar Ciclo Predictivo",
                "method": "POST",
                "path": "/api/vehicle-log/run-cycle",
                "body": "{}",
            },
        ],
    },
    {
        "id": "ocr_vehiculo",
        "title": "OCR Titulos Vehiculares",
        "comment_carga": "Prueba de CARGA: 50 usuarios, ramp-up 30s, 600s. Evaluacion de procesamiento OCR en subida de documentos vehiculares.",
        "comment_estres": "Prueba de ESTRÉS: 500 usuarios, ramp-up 10s, 300s. Punto de saturacion de CPU y memoria bajo OCR concurrente.",
        "comment_resistencia": "Prueba de RESISTENCIA: 30 usuarios, ramp-up 60s, 3600s. Verificacion de liberacion de memoria y recursos en OCR continuo.",
        "use_random": False,
        "login": True,
        "samplers": [
            {
                "name": "2. POST Escanear Titulo OCR",
                "method": "POST",
                "path": "/api/vehicles/scan-title",
                "is_multipart": True,
                "file_path": "test/jmeter/assets/sample_document.png",
                "file_param": "imagen",
                "file_mime": "image/png",
            },
        ],
    },
]

CATEGORIES = [
    {
        "cat_id": "carga",
        "dir": "test/jmeter/carga",
        "prefix": "carga_",
        "plan_title": "Plan de Pruebas de Carga - {title}",
        "thread_name": "Prueba de Carga",
        "comment_key": "comment_carga",
        "threads": 50,
        "ramp": 30,
        "duration": 600,
    },
    {
        "cat_id": "estres",
        "dir": "test/jmeter/estres",
        "prefix": "estres_",
        "plan_title": "Plan de Pruebas de Estres - {title}",
        "thread_name": "Prueba de Estres",
        "comment_key": "comment_estres",
        "threads": 500,
        "ramp": 10,
        "duration": 300,
    },
    {
        "cat_id": "resistencia",
        "dir": "test/jmeter/resistencia",
        "prefix": "resistencia_",
        "plan_title": "Plan de Pruebas de Resistencia - {title}",
        "thread_name": "Prueba de Resistencia",
        "comment_key": "comment_resistencia",
        "threads": 30,
        "ramp": 60,
        "duration": 3600,
    },
]


def render_sampler(s):
    name = html.escape(s["name"])
    path = html.escape(s["path"])
    method = s["method"]

    if s.get("is_multipart"):
        file_path = html.escape(s["file_path"])
        file_param = html.escape(s["file_param"])
        file_mime = html.escape(s["file_mime"])
        return f"""        <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{name}" enabled="true">
          <stringProp name="HTTPSampler.path">{path}</stringProp>
          <boolProp name="HTTPSampler.follow_redirects">true</boolProp>
          <stringProp name="HTTPSampler.method">{method}</stringProp>
          <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
          <boolProp name="HTTPSampler.postBodyRaw">false</boolProp>
          <boolProp name="HTTPSampler.DO_MULTIPART_POST">true</boolProp>
          <elementProp name="HTTPsampler.Files" elementType="HTTPFileArgs">
            <collectionProp name="HTTPFileArgs.files">
              <elementProp name="" elementType="HTTPFileArg">
                <stringProp name="File.path">{file_path}</stringProp>
                <stringProp name="File.paramname">{file_param}</stringProp>
                <stringProp name="File.mimetype">{file_mime}</stringProp>
              </elementProp>
            </collectionProp>
          </elementProp>
          <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
            <collectionProp name="Arguments.arguments"/>
          </elementProp>
        </HTTPSamplerProxy>
        <hashTree/>"""

    if method == "POST" and s.get("body") is not None:
        raw_body = html.escape(s["body"], quote=True)
        return f"""        <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{name}" enabled="true">
          <stringProp name="HTTPSampler.path">{path}</stringProp>
          <boolProp name="HTTPSampler.follow_redirects">true</boolProp>
          <stringProp name="HTTPSampler.method">{method}</stringProp>
          <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
          <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
          <elementProp name="HTTPsampler.Arguments" elementType="Arguments">
            <collectionProp name="Arguments.arguments">
              <elementProp name="" elementType="HTTPArgument">
                <boolProp name="HTTPArgument.always_encode">false</boolProp>
                <stringProp name="Argument.value">{raw_body}</stringProp>
                <stringProp name="Argument.metadata">=</stringProp>
              </elementProp>
            </collectionProp>
          </elementProp>
        </HTTPSamplerProxy>
        <hashTree/>"""

    return f"""        <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{name}" enabled="true">
          <stringProp name="HTTPSampler.path">{path}</stringProp>
          <boolProp name="HTTPSampler.follow_redirects">true</boolProp>
          <stringProp name="HTTPSampler.method">{method}</stringProp>
          <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
          <boolProp name="HTTPSampler.postBodyRaw">false</boolProp>
          <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
            <collectionProp name="Arguments.arguments"/>
          </elementProp>
        </HTTPSamplerProxy>
        <hashTree/>"""


def build_plan(m, cat):
    plan_name = cat["plan_title"].format(title=m["title"])
    comment = m[cat["comment_key"]]
    threads = cat["threads"]
    ramp = cat["ramp"]
    duration = cat["duration"]
    thread_name = cat["thread_name"]

    login_sampler = ""
    if m.get("login"):
        login_sampler = """        <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="1. Login Admin" enabled="true">
          <stringProp name="HTTPSampler.path">/auth/do_login</stringProp>
          <boolProp name="HTTPSampler.follow_redirects">true</boolProp>
          <stringProp name="HTTPSampler.method">POST</stringProp>
          <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
          <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
          <elementProp name="HTTPsampler.Arguments" elementType="Arguments">
            <collectionProp name="Arguments.arguments">
              <elementProp name="" elementType="HTTPArgument">
                <boolProp name="HTTPArgument.always_encode">false</boolProp>
                <stringProp name="Argument.value">{&quot;email&quot;:&quot;admin@transalca.com&quot;,&quot;password&quot;:&quot;Admin123!&quot;}</stringProp>
                <stringProp name="Argument.metadata">=</stringProp>
              </elementProp>
            </collectionProp>
          </elementProp>
        </HTTPSamplerProxy>
        <hashTree/>
"""

    random_sampler = ""
    if m.get("use_random"):
        random_sampler = """        <RandomVariableConfig guiclass="TestBeanGUI" testclass="RandomVariableConfig" testname="Random Variable" enabled="true">
          <stringProp name="maximumValue">99999999</stringProp>
          <stringProp name="minimumValue">10000000</stringProp>
          <stringProp name="outputFormat"></stringProp>
          <boolProp name="perThread">false</boolProp>
          <stringProp name="randomSeed"></stringProp>
          <stringProp name="variableName">random_id</stringProp>
        </RandomVariableConfig>
        <hashTree/>
"""

    samplers_xml = "\n".join(render_sampler(s) for s in m["samplers"])

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="{plan_name}" enabled="true">
      <stringProp name="TestPlan.comments">{comment}</stringProp>
      <boolProp name="TestPlan.functional_mode">false</boolProp>
      <boolProp name="TestPlan.tearDown_on_shutdown">true</boolProp>
      <boolProp name="TestPlan.serialize_threadgroups">false</boolProp>
      <elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" testclass="Arguments" testname="User Defined Variables" enabled="true">
        <collectionProp name="Arguments.arguments">
          <elementProp name="HOST" elementType="Argument">
            <stringProp name="Argument.name">HOST</stringProp>
            <stringProp name="Argument.value">localhost</stringProp>
            <stringProp name="Argument.metadata">=</stringProp>
          </elementProp>
          <elementProp name="PORT" elementType="Argument">
            <stringProp name="Argument.name">PORT</stringProp>
            <stringProp name="Argument.value">5000</stringProp>
            <stringProp name="Argument.metadata">=</stringProp>
          </elementProp>
        </collectionProp>
      </elementProp>
    </TestPlan>
    <hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="{thread_name}">
        <intProp name="ThreadGroup.num_threads">{threads}</intProp>
        <intProp name="ThreadGroup.ramp_time">{ramp}</intProp>
        <longProp name="ThreadGroup.duration">{duration}</longProp>
        <longProp name="ThreadGroup.delay">0</longProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.on_sample_error">continue</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <intProp name="LoopController.loops">-1</intProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
      </ThreadGroup>
      <hashTree>
        <ConfigTestElement guiclass="HttpDefaultsGui" testclass="ConfigTestElement" testname="HTTP Request Defaults" enabled="true">
          <stringProp name="HTTPSampler.domain">${{HOST}}</stringProp>
          <stringProp name="HTTPSampler.port">${{PORT}}</stringProp>
          <stringProp name="HTTPSampler.protocol">http</stringProp>
          <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
            <collectionProp name="Arguments.arguments"/>
          </elementProp>
          <stringProp name="HTTPSampler.implementation">HttpClient4</stringProp>
        </ConfigTestElement>
        <hashTree/>
        <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="HTTP Header Manager" enabled="true">
          <collectionProp name="HeaderManager.headers">
            <elementProp name="" elementType="Header">
              <stringProp name="Header.name">Content-Type</stringProp>
              <stringProp name="Header.value">application/json</stringProp>
            </elementProp>
            <elementProp name="" elementType="Header">
              <stringProp name="Header.name">Accept</stringProp>
              <stringProp name="Header.value">application/json</stringProp>
            </elementProp>
          </collectionProp>
        </HeaderManager>
        <hashTree/>
        <CookieManager guiclass="CookiePanel" testclass="CookieManager" testname="HTTP Cookie Manager" enabled="true">
          <collectionProp name="CookieManager.cookies"/>
          <boolProp name="CookieManager.clearEachIteration">true</boolProp>
          <boolProp name="CookieManager.controlledByThreadGroup">false</boolProp>
        </CookieManager>
        <hashTree/>
{login_sampler}{random_sampler}{samplers_xml}
        <ResultCollector guiclass="ViewResultsFullVisualizer" testclass="ResultCollector" testname="View Results Tree" enabled="true">
          <boolProp name="ResultCollector.error_logging">false</boolProp>
          <objProp>
            <name>saveConfig</name>
            <value class="SampleSaveConfiguration">
              <time>true</time>
              <latency>true</latency>
              <timestamp>true</timestamp>
              <success>true</success>
              <label>true</label>
              <code>true</code>
              <message>true</message>
              <threadName>true</threadName>
              <dataType>true</dataType>
              <encoding>false</encoding>
              <assertions>true</assertions>
              <subresults>true</subresults>
              <responseData>false</responseData>
              <samplerData>false</samplerData>
              <xml>false</xml>
              <fieldNames>true</fieldNames>
              <responseHeaders>false</responseHeaders>
              <requestHeaders>false</requestHeaders>
              <responseDataOnError>false</responseDataOnError>
              <saveAssertionResultsFailureMessage>true</saveAssertionResultsFailureMessage>
              <assertionsResultsToSave>0</assertionsResultsToSave>
              <bytes>true</bytes>
              <sentBytes>true</sentBytes>
              <url>true</url>
              <threadCounts>true</threadCounts>
              <idleTime>true</idleTime>
              <connectTime>true</connectTime>
            </value>
          </objProp>
          <stringProp name="filename"></stringProp>
        </ResultCollector>
        <hashTree/>
        <ResultCollector guiclass="SummaryReport" testclass="ResultCollector" testname="Summary Report" enabled="true">
          <boolProp name="ResultCollector.error_logging">false</boolProp>
          <objProp>
            <name>saveConfig</name>
            <value class="SampleSaveConfiguration">
              <time>true</time>
              <latency>true</latency>
              <timestamp>true</timestamp>
              <success>true</success>
              <label>true</label>
              <code>true</code>
              <message>true</message>
              <threadName>true</threadName>
              <dataType>true</dataType>
              <encoding>false</encoding>
              <assertions>true</assertions>
              <subresults>true</subresults>
              <responseData>false</responseData>
              <samplerData>false</samplerData>
              <xml>false</xml>
              <fieldNames>true</fieldNames>
              <responseHeaders>false</responseHeaders>
              <requestHeaders>false</requestHeaders>
              <responseDataOnError>false</responseDataOnError>
              <saveAssertionResultsFailureMessage>true</saveAssertionResultsFailureMessage>
              <assertionsResultsToSave>0</assertionsResultsToSave>
              <bytes>true</bytes>
              <sentBytes>true</sentBytes>
              <url>true</url>
              <threadCounts>true</threadCounts>
              <idleTime>true</idleTime>
              <connectTime>true</connectTime>
            </value>
          </objProp>
          <stringProp name="filename"></stringProp>
        </ResultCollector>
        <hashTree/>
        <ResultCollector guiclass="GraphVisualizer" testclass="ResultCollector" testname="Gráfico de Resultados" enabled="true">
          <boolProp name="ResultCollector.error_logging">false</boolProp>
          <objProp>
            <name>saveConfig</name>
            <value class="SampleSaveConfiguration">
              <time>true</time>
              <latency>true</latency>
              <timestamp>true</timestamp>
              <success>true</success>
              <label>true</label>
              <code>true</code>
              <message>true</message>
              <threadName>true</threadName>
              <dataType>true</dataType>
              <encoding>false</encoding>
              <assertions>true</assertions>
              <subresults>true</subresults>
              <responseData>false</responseData>
              <samplerData>false</samplerData>
              <xml>false</xml>
              <fieldNames>true</fieldNames>
              <responseHeaders>false</responseHeaders>
              <requestHeaders>false</requestHeaders>
              <responseDataOnError>false</responseDataOnError>
              <saveAssertionResultsFailureMessage>true</saveAssertionResultsFailureMessage>
              <assertionsResultsToSave>0</assertionsResultsToSave>
              <bytes>true</bytes>
              <sentBytes>true</sentBytes>
              <url>true</url>
              <threadCounts>true</threadCounts>
              <idleTime>true</idleTime>
              <connectTime>true</connectTime>
            </value>
          </objProp>
          <stringProp name="filename"></stringProp>
        </ResultCollector>
        <hashTree/>
      </hashTree>
    </hashTree>
  </hashTree>
</jmeterTestPlan>
"""


def main():
    created = 0
    for m in MODULES:
        for cat in CATEGORIES:
            os.makedirs(cat["dir"], exist_ok=True)
            filename = f"{cat['prefix']}{m['id']}.jmx"
            filepath = os.path.join(cat["dir"], filename)
            content = build_plan(m, cat)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            created += 1
            print(f"Created {filepath}")
    print(f"Total test plans created: {created}")


if __name__ == "__main__":
    main()

