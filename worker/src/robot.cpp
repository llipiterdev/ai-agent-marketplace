// Robot periódico. Se usa en dos servicios según la variable ROBOT_TAREA:
//
//  - aprobacion: simula a un administrador; cada minuto aprueba las solicitudes
//    con el perfil completo. Las incompletas quedan para revisión manual.
//  - despacho: cada segundo lanza las ejecuciones programadas que cumplen su
//    condición.

#include <curl/curl.h>

#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <sstream>
#include <string>
#include <unistd.h>

static volatile bool detener = false;

// Criterios de un perfil completo
static const int MIN_NOMBRE = 3;
static const int MIN_DESCRIPCION = 30;

static void manejar_senal(int) { detener = true; }

static size_t acumular(char* datos, size_t tam, size_t n, void* destino) {
    static_cast<std::string*>(destino)->append(datos, tam * n);
    return tam * n;
}

static std::string pedir(const std::string& url, const std::string& token, bool esPost, long* codigo) {
    std::string cuerpo;
    CURL* curl = curl_easy_init();
    if (!curl) return cuerpo;

    std::string encabezado = "X-Internal-Token: " + token;
    curl_slist* encabezados = curl_slist_append(nullptr, encabezado.c_str());
    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, encabezados);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 15L);
    if (esPost) curl_easy_setopt(curl, CURLOPT_POSTFIELDS, "");
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, acumular);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &cuerpo);

    if (curl_easy_perform(curl) == CURLE_OK) {
        curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, codigo);
    } else {
        *codigo = 0;
    }
    curl_slist_free_all(encabezados);
    curl_easy_cleanup(curl);
    return cuerpo;
}

static void aprobar_solicitudes(const std::string& backend, const std::string& token) {
    long codigo = 0;
    std::string respuesta = pedir(backend + "/api/internal/pendientes", token, false, &codigo);
    if (codigo != 200) {
        std::cout << "[robot] El backend respondió " << codigo << std::endl;
        return;
    }

    std::istringstream lineas(respuesta);
    std::string linea;
    int aprobadas = 0, incompletas = 0;
    while (std::getline(lineas, linea)) {
        // Formato: id|largo del nombre|largo de la descripción
        long id = 0;
        int nombre = 0, descripcion = 0;
        if (std::sscanf(linea.c_str(), "%ld|%d|%d", &id, &nombre, &descripcion) != 3) continue;

        if (nombre < MIN_NOMBRE || descripcion < MIN_DESCRIPCION) {
            incompletas++;
            continue;
        }
        long resultado = 0;
        pedir(backend + "/api/internal/pendientes/" + std::to_string(id) + "/aprobar", token, true, &resultado);
        if (resultado == 200) {
            aprobadas++;
            std::cout << "[robot] Cuenta #" << id << " aprobada" << std::endl;
        }
    }
    std::cout << "[robot] Ciclo terminado. Aprobadas: " << aprobadas
              << ", incompletas: " << incompletas << std::endl;
}

static void despachar_programadas(const std::string& backend, const std::string& token) {
    long codigo = 0;
    std::string respuesta = pedir(backend + "/api/internal/programadas", token, false, &codigo);
    if (codigo != 200) {
        std::cout << "[robot] El backend respondió " << codigo << std::endl;
        return;
    }

    std::istringstream lineas(respuesta);
    long id = 0;
    while (!detener && lineas >> id) {
        long resultado = 0;
        pedir(backend + "/api/internal/programadas/" + std::to_string(id) + "/despachar", token, true, &resultado);
        std::cout << "[robot] Programación #" << id << " despachada, respuesta " << resultado << std::endl;
    }
}

static void ejecutar_ciclo(const std::string& tarea, const std::string& backend, const std::string& token) {
    if (tarea == "despacho") {
        despachar_programadas(backend, token);
    } else {
        aprobar_solicitudes(backend, token);
    }
}

int main() {
    signal(SIGTERM, manejar_senal);
    signal(SIGINT, manejar_senal);

    const char* backend = getenv("BACKEND_URL");
    const char* token = getenv("WORKER_TOKEN");
    const char* intervalo_txt = getenv("WORKER_INTERVAL_SECONDS");
    std::string url_backend = backend ? backend : "http://backend:8000";
    if (!token || !*token) {
        std::cerr << "[robot] Falta la variable WORKER_TOKEN." << std::endl;
        return 1;
    }
    std::string token_worker = token;
    const char* tarea_txt = getenv("ROBOT_TAREA");
    std::string tarea = tarea_txt ? tarea_txt : "aprobacion";
    int intervalo = intervalo_txt ? atoi(intervalo_txt) : 60;
    if (intervalo < 1) intervalo = 60;

    curl_global_init(CURL_GLOBAL_DEFAULT);
    std::cout << "[robot] Iniciado. Tarea: " << tarea << ", intervalo: " << intervalo << " s" << std::endl;

    while (!detener) {
        ejecutar_ciclo(tarea, url_backend, token_worker);
        for (int i = 0; i < intervalo * 5 && !detener; i++) {
            usleep(200000);
        }
    }

    curl_global_cleanup();
    std::cout << "[robot] Detenido." << std::endl;
    return 0;
}
