# Colaborar con Persona4Port

¡Gracias por querer mejorar el port! Nos encantan las contribuciones de la
comunidad. Puedes clonar el repositorio, estudiar los módulos, probar cambios
y compartirlos mediante un pull request. También son bienvenidos los reportes
de errores, pruebas en Old 3DS, traducciones, documentación y propuestas.

## Empezar

1. Haz un fork en GitHub y clona tu fork.
2. Crea una rama para tu cambio.
3. Revisa el código y las pruebas. Describe cómo verificaste el cambio.
4. Sube tu rama y abre un pull request al repositorio original.

```sh
git clone https://github.com/TU_USUARIO/p4-3ds-beta.git
cd p4-3ds-beta
git switch -c mi-mejora
python3 -m unittest discover -s preparador/english/tests -v
git add <archivos>
git commit -m "Describe el cambio"
git push -u origin mi-mejora
```

Si vas a tocar el motor, consulta [la guía de compilación](BUILDING.md).
Los cambios de rendimiento deberían incluir la escena, modelo de consola,
configuración y mediciones antes y después cuando sea posible. Para reportar
un fallo, indica la revisión, los pasos para reproducirlo y el mensaje de error.
Evita adjuntar archivos del juego o partidas personales a los issues.

## English

Community contributions are welcome. Fork and clone the repository, create a
branch, run the tests and open a pull request. Bug reports, hardware testing,
translations and documentation are useful too. See [BUILDING.md](BUILDING.md)
for build instructions. Please do not upload game files or personal saves.

## Licencias

El código original del proyecto se ofrece bajo la licencia [MIT](LICENSE).
Los componentes de terceros conservan sus propias licencias. Los derechos
sobre Persona 4 y sus recursos pertenecen a sus titulares. No incluyas ISO,
CVM, vídeos, ejecutables originales ni otros recursos del juego en tus cambios.
Consulta [los avisos de terceros](THIRD_PARTY_NOTICES.md).
