/**
 * Copixts Co. — pone el icono y los datos del programa en el .exe de Windows
 * sin necesitar Wine (se usa al compilar desde Linux/Mac).
 * electron-builder lo llama como "afterPack".
 * En Mac pone una firma "ad-hoc" (gratis, sin certificado de Apple): sin ninguna firma,
 * los Mac con chip Apple dicen que la app "está dañada"; con ella basta con aprobarla una
 * vez en Ajustes del Sistema → Privacidad y seguridad → "Abrir igualmente".
 */
const fs = require('fs');
const path = require('path');

exports.default = async function (context) {
    if (context.electronPlatformName === 'darwin') return firmaMac(context);
    if (context.electronPlatformName !== 'win32') return;
    const ResEdit = await import('resedit');
    const PE = await import('pe-library');
    const { productFilename } = context.packager.appInfo;
    const exePath = path.join(context.appOutDir, `${productFilename}.exe`);
    const exe = PE.NtExecutable.from(fs.readFileSync(exePath), { ignoreCert: true });
    const res = PE.NtExecutableResource.from(exe);

    const iconFile = ResEdit.Data.IconFile.from(fs.readFileSync(path.resolve(__dirname, '..', 'src/assets/images/icon/icon.ico')));
    const groups = ResEdit.Resource.IconGroupEntry.fromEntries(res.entries);
    const iconId = groups.length ? groups[0].id : 1;
    const lang = groups.length ? groups[0].lang : 1033;
    ResEdit.Resource.IconGroupEntry.replaceIconsForResource(res.entries, iconId, lang, iconFile.icons.map(i => i.data));

    const vi = ResEdit.Resource.VersionInfo.fromEntries(res.entries)[0];
    if (vi) {
        const version = context.packager.appInfo.version;
        const [a, b, c] = version.split('.').map(n => parseInt(n) || 0);
        vi.setFileVersion(a, b, c, 0, 1033);
        vi.setProductVersion(a, b, c, 0, 1033);
        vi.setStringValues({ lang: 1033, codepage: 1200 }, {
            FileDescription: 'Copixts Co Launcher',
            ProductName: 'Copixts Co Launcher',
            CompanyName: 'Copixts Co.',
            LegalCopyright: 'Copixts Co. — basado en Selvania Launcher de Luuxis',
            OriginalFilename: `${productFilename}.exe`,
            InternalName: productFilename
        });
        vi.outputToResourceEntries(res.entries);
    }
    res.outputResource(exe);
    fs.writeFileSync(exePath, Buffer.from(exe.generate()));
    console.log('  • icono de Copixts Co. aplicado a', path.basename(exePath));
};

async function firmaMac(context) {
    // Con "universal" se llama 3 veces (x64, arm64 y la unión): solo se firma la app final.
    const { Arch } = require('builder-util');
    if (context.arch !== Arch.universal && context.arch !== Arch.arm64 && context.arch !== Arch.x64) return;
    if (context.arch !== Arch.universal && /-temp$/.test(context.appOutDir)) return;
    const { execFileSync } = require('child_process');
    const app = path.join(context.appOutDir, `${context.packager.appInfo.productFilename}.app`);
    try {
        execFileSync('codesign', ['--force', '--deep', '--sign', '-', app], { stdio: 'inherit' });
        execFileSync('codesign', ['--verify', '--deep', '--strict', app], { stdio: 'inherit' });
        console.log('  • firma ad-hoc aplicada a', path.basename(app));
    } catch (e) {
        console.warn('  • no se pudo firmar la app de Mac (se publica sin firma):', e.message);
    }
}
