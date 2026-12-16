/**
 * Copixts Co. — pone el icono y los datos del programa en el .exe de Windows
 * sin necesitar Wine (se usa al compilar desde Linux/Mac).
 * electron-builder lo llama como "afterPack".
 */
const fs = require('fs');
const path = require('path');

exports.default = async function (context) {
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
