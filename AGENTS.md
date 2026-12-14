# BOXOX の開発ルール

- 公開アプリと非公開データを分離する。実データ、画像、認証情報、画面の実例をコミット・ログ・PRに含めない。実リポジトリへの同期テストは禁止。架空データとモックを使う。
- index.html の COLLS、normalize、fixMemoNos、削除記録と既存の作品別キーに互換性を保つ。commit → scheduleSync → syncNow → syncSnapshot が保存経路。reconcile と mergeDb を変更する際は同時編集と削除を検証する。
- buildStoryBible は全体・セクション共通。renderLibrary は同期的に描画し、finishLibrary でハッシュ化する。描画中の一時的な db 差し替えに await を挟まない。新分類は folderRules、生成パスは managedPath とテストも確認する。本文からの設定推測や要約を行わない。
- changesFor で管理範囲とSHAを照合する。画像や手動ファイルを一括削除しない。非公開確認、HTTPエラー処理、force:false を維持する。
- README のテストを実施し、iPhone幅、作品分離、同期失敗表示、オフライン復帰を確認する。配信変更時は APP_VERSION、APP_DATE、sw.js のシェルキャッシュを更新し、画像キャッシュを保持する。
- 作業ブランチで変更し、CHANGELOG.md と検証結果・未検証事項を添えてPRを作成する。承認前に本番へマージしない。
