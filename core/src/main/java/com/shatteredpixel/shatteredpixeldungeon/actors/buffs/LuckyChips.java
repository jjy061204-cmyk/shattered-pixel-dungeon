/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러의 행운 칩
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Statue;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.GuardianTrap;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.MobSpawner;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DealersRake;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndGacha;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Visual;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.io.IOException;
import java.util.ArrayList;

//운명의 딜러의 행운 칩. 뽑기 1번에 칩 1개.
// - 적 10마리(단골 손님으로 9/8/7마리)를 쓰러뜨릴 때마다 1개 (경험치를 주는 처치만)
// - 챔피언(희귀 변종 포함) 3마리마다 1개 더
// - 보스를 쓰러뜨리면 10개, 전직하면 기념으로 10개
// 오른쪽 아래 행동 버튼을 누르면 뽑기 창이 열림
public class LuckyChips extends Buff implements ActionIndicator.Action {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	public static final int WELCOME_CHIPS = 10;
	public static final int BOSS_CHIPS = 10;
	public static final int KILLS_PER_CHIP = 10;
	public static final int CHAMPS_PER_CHIP = 3;
	public static final int HISTORY_MAX = 60;
	public static final float TIME_TO_PULL = 1f;

	public static final int CHIP_COLOR = 0xFFC84A;

	public int chips = 0;
	public int kills = 0;
	public int champs = 0;
	public int pity5 = 0;
	public int pity4 = 0;
	public int threes = 0;          //3성이 이어진 횟수 (극한의 승부사 벼랑 끝 승부)
	public int pulls = 0;
	public boolean[] guaranteed = new boolean[ Gacha.Banner.values().length ];
	public int lastBanner = 0;      //마지막에 본 배너 (Gacha.Banner 순서 번호)
	//지금 열려 있는 테마 배너 셋 (Gacha.Banner 순서 번호). 보스를 쓰러뜨릴 때마다 무작위로 바뀜
	private int[] slots = null;

	public Gacha.Banner[] themeSlots(){
		if (slots == null || slots.length != Gacha.THEME_SLOTS) rerollSlots();
		Gacha.Banner[] out = new Gacha.Banner[ slots.length ];
		for (int i = 0; i < slots.length; i++) out[i] = Gacha.Banner.values()[ slots[i] ];
		return out;
	}

	//뽑기 창에서 넘기는 순서: 테마 배너 셋 → 골동품 경매 → 행운의 테이블
	public Gacha.Banner[] display(){
		Gacha.Banner[] t = themeSlots();
		Gacha.Banner[] out = new Gacha.Banner[ t.length + 2 ];
		System.arraycopy( t, 0, out, 0, t.length );
		out[ t.length ] = Gacha.Banner.AUCTION;
		out[ t.length + 1 ] = Gacha.Banner.TABLE;
		return out;
	}

	public int displayIndex( Gacha.Banner b ){
		Gacha.Banner[] d = display();
		for (int i = 0; i < d.length; i++) if (d[i] == b) return i;
		return 0;
	}

	//테마 배너 셋을 무작위로 (서로 다르게)
	public void rerollSlots(){
		ArrayList<Gacha.Banner> pool = Gacha.themeBanners();
		java.util.Collections.shuffle( pool, new java.util.Random( Random.Long() ) );
		int n = Math.min( Gacha.THEME_SLOTS, pool.size() );
		slots = new int[ n ];
		for (int i = 0; i < n; i++) slots[i] = pool.get( i ).ordinal();
	}
	private boolean welcomed = false;

	//뽑기 기록 (최근 것이 뒤)
	public static class Record {
		public int stars, image, banner, depth;
		public String name;
		public boolean featured;
	}
	public final ArrayList<Record> history = new ArrayList<>();

	// ---- 특성 ----

	public static int killsPerChip( Hero hero ){
		//마스터: 적 한 마리마다 칩 1개
		if (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMaster( hero )) return 1;
		return KILLS_PER_CHIP - (hero == null ? 0 : hero.pointsInTalent( Talent.REGULAR_CUSTOMER ));
	}

	public static int pity5Cap( Hero hero ){
		//마스터: 확률이 낮은 대신 칩이 많으므로 천장이 높음 (카드 카운팅은 10회씩)
		if (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMaster( hero )){
			return Gacha.PITY_5_MASTER - 10 * hero.pointsInTalent( Talent.CARD_COUNTING )
					- com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.pityBonus( hero );
		}
		return Gacha.PITY_5 - 5 * (hero == null ? 0 : hero.pointsInTalent( Talent.CARD_COUNTING ));
	}

	public static float bonusCardChance( Hero hero ){
		return hero == null ? 0 : hero.pointsInTalent( Talent.BONUS_CARD ) / 3f;
	}

	// ---- 칩 얻기 ----

	private static boolean isDealer( Hero hero ){
		return hero != null && hero.isAlive()
				&& (hero.subClass == HeroSubClass.FATE_DEALER || com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMaster( hero ));
	}

	public static boolean isChampion( Mob m ){
		return m.fellChampion || !m.buffs( ChampionEnemy.class ).isEmpty() || MobSpawner.RARE_ALTS.containsValue( m.getClass() );
	}

	//칩으로 세는 적인지: 누가·무엇으로 쓰러뜨렸든(주문서·완드·물약·함정·낙하·동료·지형) 영웅 레벨과 상관없이 셈.
	//끝없이 나오는 소환수·분열체·퀘스트 몹(maxLvl <= 0 이거나 원래 경험치가 없음)만 뺌
	public static boolean countsForChips( Mob m ){
		if (m == null || m.maxLvl <= 0) return false;
		if (m.EXP > 0 || m.chipFell) return true;
		//석상은 경험치가 없지만 진짜 적으로 셈 (함정 수호자는 뺌)
		return m instanceof Statue && !(m instanceof GuardianTrap.Guardian);
	}

	public static void onEnemySlain( Mob m ){
		Hero hero = Dungeon.hero;
		if (!isDealer( hero ) || !countsForChips( m )) return;
		//보스 방이 잠긴 동안에는 졸개를 세지 않음 (보스는 따로 10개)
		if (!Regeneration.regenOn()) return;
		LuckyChips lc = Buff.affect( hero, LuckyChips.class );
		//딜러의 갈퀴를 들고 있으면 처치를 두 배로 셈
		int k = (hero.belongings.weapon() instanceof DealersRake
				|| hero.belongings.weapon() instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.HouseOfFortune) ? 2 : 1;
		lc.addKills( k, isChampion( m ) );
	}

	public static void onBossSlain(){
		Hero hero = Dungeon.hero;
		if (!isDealer( hero )) return;
		LuckyChips lc = Buff.affect( hero, LuckyChips.class );
		lc.gain( BOSS_CHIPS );
		GLog.p( Messages.get( LuckyChips.class, "boss_chips", BOSS_CHIPS ) );
		//테마 배너 셋이 새로 바뀜
		lc.rerollSlots();
		Gacha.Banner[] t = lc.themeSlots();
		StringBuilder names = new StringBuilder();
		for (int i = 0; i < t.length; i++){
			if (i > 0) names.append( " · " );
			names.append( t[i].title() );
		}
		GLog.h( Messages.get( LuckyChips.class, "banners_changed", names.toString() ) );
	}

	private void addKills( int k, boolean champ ){
		Hero hero = target instanceof Hero ? (Hero) target : null;
		int per = killsPerChip( hero );
		kills += k;
		int got = 0;
		while (kills >= per){
			kills -= per;
			got++;
		}
		if (champ){
			champs++;
			if (champs >= CHAMPS_PER_CHIP){
				champs -= CHAMPS_PER_CHIP;
				got++;
			}
		}
		if (got > 0) gain( got );
		else refreshButton();
	}

	//칩 슈터가 칩 하나를 씀
	public void spendChip(){
		if (chips > 0) chips--;
		refreshButton();
	}

	public void gain( int n ){
		chips += n;
		if (target != null && target.sprite != null){
			target.sprite.showStatus( CHIP_COLOR, Messages.get( this, "gain", n ) );
			target.sprite.emitter().burst( Speck.factory( Speck.COIN ), Math.min( 12, 2 + n ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.7f, 1.3f );
		refreshButton();
		if (ActionIndicator.action == this && ActionIndicator.instance != null){
			ActionIndicator.instance.flash();
		}
	}

	//마스터: 처음부터 뽑기를 가지고 시작 (시작 칩 10개, 한 번만)
	public void welcomeMaster(){
		if (!welcomed){
			welcomed = true;
			chips += WELCOME_CHIPS;
		}
		refreshButton();
	}

	//전직 기념 칩 (한 번만)
	public void welcome(){
		if (!welcomed){
			welcomed = true;
			chips += WELCOME_CHIPS;
			GLog.p( Messages.get( this, "welcome", WELCOME_CHIPS ) );
		}
		refreshButton();
	}

	// ---- 뽑기 ----

	public boolean canPull( int count ){
		return chips >= count && target instanceof Hero && ((Hero) target).ready;
	}

	//칩을 쓰고 뽑은 결과를 돌려줌. 아이템은 바로 가방에 넣고, 가방이 차면 발밑에 떨어뜨림
	public ArrayList<Gacha.Result> pull( Gacha.Banner banner, int count ){
		if (!(target instanceof Hero) || chips < count) return null;
		Hero hero = (Hero) target;

		chips -= count;
		lastBanner = banner.ordinal();

		int n = count;
		boolean bonus = count >= 10 && Random.Float() < bonusCardChance( hero );
		if (bonus) n++;

		ArrayList<Gacha.Result> results = new ArrayList<>();
		for (int i = 0; i < n; i++){
			Gacha.Result r = Gacha.roll( this, banner );
			r.bonus = bonus && i == n - 1;
			results.add( r );
			record( r );
			pulls++;
		}

		int best = 3;
		for (Gacha.Result r : results){
			Item it = r.item;
			best = Math.max( best, r.stars );
			r.shown = it.duplicate();
			if (!it.collect( hero.belongings.backpack )){
				Dungeon.level.drop( it, hero.pos ).sprite.drop();
				r.dropped = true;
			}
			if (r.stars >= 4){
				String msg = Messages.get( this, r.stars == 6 ? "got_6" : (r.stars == 5 ? "got_5" : "got_4"), it.title() );
				if (r.stars >= 5) GLog.p( msg ); else GLog.i( msg );
			}
		}
		//모드: 마스터 하우스의 눈 · 승자의 여유
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.onPulled( hero, results );

		int threes = 0;
		for (Gacha.Result r : results) if (r.stars == 3) threes++;
		if (threes > 0) GLog.i( Messages.get( this, "got_3", threes ) );
		if (bonus) GLog.p( Messages.get( this, "bonus_card" ) );

		if (hero.sprite != null){
			hero.sprite.operate( hero.pos );
			hero.sprite.emitter().burst( Speck.factory( best == 5 ? Speck.STAR : Speck.COIN ), best == 5 ? 10 : 5 );
		}
		refreshButton();

		//되돌려 다시 뽑지 못하게 결과를 바로 저장 (영웅의 차례일 때 저장)
		try {
			Dungeon.saveAll();
		} catch (IOException e) {
			ShatteredPixelDungeon.reportException( e );
		}

		hero.spendAndNext( TIME_TO_PULL );
		return results;
	}

	private void record( Gacha.Result r ){
		Record rec = new Record();
		rec.stars = r.stars;
		rec.image = r.item.image();
		rec.name = r.item.title();
		rec.banner = r.banner.ordinal();
		rec.depth = Dungeon.depth;
		rec.featured = r.featured;
		history.add( rec );
		while (history.size() > HISTORY_MAX) history.remove( 0 );
	}

	// ---- 행동 버튼 ----

	private boolean wantsButton(){
		return target instanceof Hero && target == Dungeon.hero && target.isAlive()
				&& (((Hero) target).subClass == HeroSubClass.FATE_DEALER
					|| com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMaster( (Hero) target ));
	}

	public void refreshButton(){
		Item.updateQuickslot();   //칩 케이스의 칩 수
		if (wantsButton()){
			if (ActionIndicator.action != this) ActionIndicator.setAction( this );
			else ActionIndicator.refresh();
		} else if (ActionIndicator.action == this){
			ActionIndicator.clearAction( this );
		}
	}

	//다른 버튼에 자리를 빼앗겼다가 비면 다시 띄움
	@Override
	public boolean act() {
		if (ActionIndicator.action == null) refreshButton();
		spend( TICK );
		return true;
	}

	@Override
	public void fx( boolean on ) {
		if (on) refreshButton();
	}

	@Override
	public void detach() {
		super.detach();
		ActionIndicator.clearAction( this );
	}

	@Override
	public String actionName() {
		return Messages.get( this, "action_name" );
	}

	@Override
	public int actionIcon() {
		return HeroIcon.GACHA;
	}

	@Override
	public Visual secondaryVisual() {
		BitmapText txt = new BitmapText( PixelScene.pixelFont );
		txt.text( Integer.toString( chips ) );
		txt.hardlight( chips >= 10 ? 0xFFE080 : chips > 0 ? 0xFFFFFF : 0x999999 );
		txt.measure();
		return txt;
	}

	@Override
	public int indicatorColor() {
		return chips > 0 ? 0xB8862E : 0x5E5040;
	}

	@Override
	public void doAction() {
		GameScene.show( new WndGacha( this ) );
	}

	// ---- 버프 정보 ----

	@Override
	public String desc() {
		Hero hero = target instanceof Hero ? (Hero) target : null;
		return Messages.get( this, "desc", chips, kills, killsPerChip( hero ), champs, CHAMPS_PER_CHIP );
	}

	// ---- 저장 ----

	private static final String CHIPS       = "chips";
	private static final String KILLS       = "kills";
	private static final String CHAMPS      = "champs";
	private static final String PITY5       = "pity5";
	private static final String PITY4       = "pity4";
	private static final String PULLS       = "pulls";
	private static final String GUARANTEED  = "guaranteed";
	private static final String LAST_BANNER = "last_banner";
	private static final String WELCOMED    = "welcomed";
	private static final String H_STARS     = "h_stars";
	private static final String H_IMAGES    = "h_images";
	private static final String H_BANNERS   = "h_banners";
	private static final String H_DEPTHS    = "h_depths";
	private static final String H_NAMES     = "h_names";
	private static final String H_FEATURED  = "h_featured";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( CHIPS, chips );
		bundle.put( KILLS, kills );
		bundle.put( CHAMPS, champs );
		bundle.put( PITY5, pity5 );
		bundle.put( PITY4, pity4 );
		bundle.put( "threes", threes );
		bundle.put( PULLS, pulls );
		bundle.put( GUARANTEED, guaranteed );
		bundle.put( LAST_BANNER, lastBanner );
		if (slots != null) bundle.put( "theme_slots", slots );
		bundle.put( WELCOMED, welcomed );

		int n = history.size();
		int[] stars = new int[n], images = new int[n], banners = new int[n], depths = new int[n];
		String[] names = new String[n];
		boolean[] feat = new boolean[n];
		for (int i = 0; i < n; i++){
			Record r = history.get( i );
			stars[i] = r.stars; images[i] = r.image; banners[i] = r.banner; depths[i] = r.depth;
			names[i] = r.name; feat[i] = r.featured;
		}
		bundle.put( H_STARS, stars );
		bundle.put( H_IMAGES, images );
		bundle.put( H_BANNERS, banners );
		bundle.put( H_DEPTHS, depths );
		bundle.put( H_NAMES, names );
		bundle.put( H_FEATURED, feat );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		chips = bundle.getInt( CHIPS );
		kills = bundle.getInt( KILLS );
		champs = bundle.getInt( CHAMPS );
		pity5 = bundle.getInt( PITY5 );
		pity4 = bundle.getInt( PITY4 );
		threes = bundle.getInt( "threes" );
		pulls = bundle.getInt( PULLS );
		if (bundle.contains( GUARANTEED )){
			boolean[] g = bundle.getBooleanArray( GUARANTEED );
			for (int i = 0; i < g.length && i < guaranteed.length; i++) guaranteed[i] = g[i];
		}
		lastBanner = bundle.getInt( LAST_BANNER );
		//예전 저장: 로열 카지노 · 폭풍의 성 · 스팀펑크 공방
		if (bundle.contains( "theme_slots" )){
			slots = bundle.getIntArray( "theme_slots" );
			for (int s : slots) if (s < 0 || s >= Gacha.Banner.values().length || Gacha.Banner.values()[s].theme == null) slots = null;
		} else {
			slots = new int[]{ Gacha.Banner.CASINO.ordinal(), Gacha.Banner.STORM.ordinal(), Gacha.Banner.STEAM.ordinal() };
		}
		welcomed = bundle.getBoolean( WELCOMED );

		history.clear();
		if (bundle.contains( H_STARS )){
			int[] stars = bundle.getIntArray( H_STARS );
			int[] images = bundle.getIntArray( H_IMAGES );
			int[] banners = bundle.getIntArray( H_BANNERS );
			int[] depths = bundle.getIntArray( H_DEPTHS );
			String[] names = bundle.getStringArray( H_NAMES );
			boolean[] feat = bundle.getBooleanArray( H_FEATURED );
			for (int i = 0; i < stars.length; i++){
				Record r = new Record();
				r.stars = stars[i]; r.image = images[i]; r.banner = banners[i]; r.depth = depths[i];
				r.name = names[i]; r.featured = feat != null && i < feat.length && feat[i];
				history.add( r );
			}
		}
	}
}
