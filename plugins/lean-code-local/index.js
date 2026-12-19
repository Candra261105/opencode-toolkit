const guidance = "[lean-code-local] Untuk pekerjaan coding, gunakan skill clean-code: " +
  "perubahan terkecil yang benar dan terbaca, pakai ulang kode existing, tanpa " +
  "abstraksi spekulatif atau minifikasi. Pertahankan kontrak, validasi, izin, " +
  "penanganan error dan tes; jalankan cek relevan dan laporkan yang belum diuji. " +
  "Ikuti instruksi proyek dan permintaan pengguna; jangan ubah model atau tambah " +
  "dependensi demi meringkas. Untuk non-coding abaikan panduan gaya ini.";

export default {
  id: "lean-code-local",
  async setup(ctx) {
    const registration = await ctx.session.hook("context", event => {
      if (!event.system.some(part => part.type === "text" && part.text === guidance)) {
        event.system.push({ type: "text", text: guidance });
      }
    });
    return () => registration.dispose();
  },
};
