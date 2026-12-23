from glApp.PyOGApp import *
from glApp.Utils import *
from glApp.LoadMesh import *
from math import sin, radians
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

vertex_shader = r'''
in vec3 position;
in vec3 vertex_color;
in vec3 vertex_normal;
in vec2 vertex_uv;
uniform mat4 projection_mat;
uniform mat4 model_mat;
uniform mat4 view_mat;
out vec3 color;
out vec3 normal;
out vec3 fragpos;
out vec2 uv;
void main()
{
    gl_Position = projection_mat * inverse(view_mat) * model_mat * vec4(position, 1);
    normal = vec3(model_mat * vec4(vertex_normal, 0.0)); 
    fragpos = vec3(model_mat * vec4(position, 1));
    color = vertex_color;
    uv = vertex_uv;
}
'''

fragment_shader = r'''
in vec3 color;
in vec3 normal;
in vec3 fragpos;
in vec2 uv;
uniform sampler2D textura;
uniform vec3 luz_pos;
uniform vec3 tinte;
uniform vec3 brillo;
out vec4 frag_color;
void main()
{
    vec3 norm = normalize(normal);
    vec3 light_dir = normalize(luz_pos - fragpos);
    float diff = max(dot(norm, light_dir), 0.0);
    vec3 texel = vec3(texture(textura, uv));
    frag_color = vec4(texel * color * tinte * (diff + brillo), 1);
}
'''

PISO = -4
CENTRO_Z = -13
RADIO = 5
ALTURA_TRINEO = 2.5
GIRO_TRINEO = 1.2      
AVANCE_TRINEO = 2 * RADIO * sin(radians(GIRO_TRINEO / 2))
MAX_REGALOS = 10
EJE_Y = pygame.Vector3(0, 1, 0)
EJE_Z = pygame.Vector3(0, 0, 1)

ESTRELLAS = [(-13, 9), (-9, 5), (-5, 10), (-1, 7), (3, 11), (7, 6), (11, 9),
             (14, 3), (-14, 1), (-7, 0), (8, 1), (0, 3)]
COLORES = [(1, 0.2, 0.2), (0.2, 1, 0.3), (1, 0.85, 0.2), (0.3, 0.6, 1)]


class Navidad(PyOGApp):

    def __init__(self):
        super().__init__(100, 50, 900, 650)
        self.frame = 0
        self.regalos = []   

    def initialise(self):
        self.program_id = create_program(vertex_shader, fragment_shader)
        self.arbol = LoadMesh("models/arbol.obj", self.program_id,
                              location=pygame.Vector3(0, PISO, CENTRO_Z),
                              scale=pygame.Vector3(1.3, 1.3, 1.3),
                              move_rotation=Rotation(0.4, EJE_Y),
                              texture_file="models/arbol.png")
        # girar un poco y avanzar un poco en cada cuadro = círculo
        self.trineo = LoadMesh("models/trineo.obj", self.program_id,
                               location=pygame.Vector3(RADIO, ALTURA_TRINEO, CENTRO_Z),
                               move_rotation=Rotation(GIRO_TRINEO, EJE_Y),
                               move_translate=pygame.Vector3(0, 0, -AVANCE_TRINEO),
                               texture_file="models/trineo.png")
        self.regalo = LoadMesh("models/regalo.obj", self.program_id,
                               texture_file="models/regalo.png")
        self.suelo = LoadMesh("models/cube.obj", self.program_id,
                              location=pygame.Vector3(0, PISO - 0.25, CENTRO_Z),
                              scale=pygame.Vector3(30, 0.5, 20),
                              texture_file="models/nieve.png")
        self.estrella = LoadMesh("models/cube.obj", self.program_id)  
        self.camera = Camera(self.program_id, self.screen_width, self.screen_height)
        glEnable(GL_DEPTH_TEST)

    def enviar(self, nombre, valor):
        uniform = Uniform("vec3", valor)
        uniform.find_variable(self.program_id, nombre)
        uniform.load()

    def dibujar_estrellas(self):
        for i, (x, y) in enumerate(ESTRELLAS):
            brillo = 1 if (self.frame // 30 + i) % 2 == 0 else 0.2
            self.enviar("tinte", COLORES[i % len(COLORES)])
            self.enviar("brillo", (brillo, brillo, brillo))
            for angulo in (0, 45):   
                m = translate(identity_mat(), x, y, -24)
                m = rotateA(m, angulo, EJE_Z)
                self.estrella.transformation_mat = scale3(m, 0.6, 0.6, 0.2)
                self.estrella.draw()

    def dibujar_regalos(self):
        if self.frame % 45 == 0:
            x, y, z = self.trineo.transformation_mat[:3, 3]
            self.regalos.append([x, y, z, 0.08, 0.2])
            if len(self.regalos) > MAX_REGALOS:
                self.regalos.pop(0)

        for r in self.regalos:
            r[4] = min(r[4] + 0.012, 0.9)      
            r[3] -= 0.004                      
            r[1] += r[3]                       
            if r[1] <= PISO + r[4] / 2:        
                r[1] = PISO + r[4] / 2
                r[3] = 0
            m = translate(identity_mat(), r[0], r[1], r[2])
            self.regalo.transformation_mat = scale3(m, r[4], r[4], r[4])
            self.regalo.draw()

    def display(self):
        self.frame += 1
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glUseProgram(self.program_id)
        self.camera.update()
        self.enviar("luz_pos", (3, 5, -2))

        self.dibujar_estrellas()

        self.enviar("tinte", (1, 1, 1))
        self.enviar("brillo", (0.2, 0.2, 0.2))
        self.suelo.draw()
        self.arbol.draw()
        self.trineo.draw()
        self.dibujar_regalos()


Navidad().mainloop()