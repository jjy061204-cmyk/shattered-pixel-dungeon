/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 『이차원 소환서』 — 소환사의 전용 무기 (12-22 아침, 예전에는 유물 ContractRing)
 *  - 소환수 저장: 소환수는 이 책 속에 담김 (vault — 담는 수 제한 없음, TamingCapsule.get()이 이 책의 저장소를 돌려줌)
 *  - 계약: 고른 주문서들을 바치면 장수만큼 계약이 쌓이고, 5장마다 소환 주문서 한 장 — WndContract
 *  - 숙련: 들고 소환하면 숙련이 쌓여 최대 5 — 숙련마다 높은 별 소환수가 나올 확률이 오름 (Summoning.odds)
 *  - 무기: 손에 들면 소환사에게 방어력(defenseFactor)과 마법 방어력(magicBlock)을 줌
 *  - 강화: 소환수 능력치는 강화마다 1.5%만 오름. 대신 +5에 전용기 '차원 결속', +10에 궁극기 '이차원 강림'
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.Scroll;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndContract;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndSummonBook;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.Map;

public class SummonTome extends MeleeWeapon {

	public static final String AC_CONTRACT = "CONTRACT";
	public static final String AC_BOOK = "BOOK";
	public static final String AC_SKILL = "TOME_SKILL";
	public static final String AC_ULT = "TOME_ULT";
	public static final int PER_SCROLL = ContractRing.PER_SCROLL;
	public static final int MASTERY_CAP = ContractRing.MASTERY_CAP;
	public static final int SKILL_LVL = 5, ULT_LVL = 10;
	public static final int SKILL_CD = 80, ULT_CD = 250;

	{
		image = ItemSpriteSheet.SUMMON_TOME;
		hitSound = Assets.Sounds.HIT_MAGIC;
		hitSoundPitch = 1.1f;
		tier = 1;
		unique = true;
		bones = false;
		defaultAction = AC_BOOK;
	}

	private SummonVault vault = new SummonVault();
	private int mastery = 0, masteryExp = 0;
	private int contracts = 0;
	private final HashSet<String> legends = new HashSet<>();
	public int skillCd = 0, ultCd = 0;

	//시공의 결정 보관함 (1~4성, 칸 0은 안 씀)
	private final int[] crystals = new int[TimeCrystal.MAX_STARS + 1];

	public int crystals( int stars ){
		return stars < 1 || stars > TimeCrystal.MAX_STARS ? 0 : crystals[stars];
	}
	public void addCrystals( int stars, int n ){
		if (stars < 1 || stars > TimeCrystal.MAX_STARS) return;
		crystals[stars] = Math.max( 0, crystals[stars] + n );
	}
	//가방에 있는 결정을 모두 책 속으로
	public void absorbCrystals( Hero hero ){
		if (hero == null) return;
		ArrayList<TimeCrystal> all = new ArrayList<>();
		for (Item it : hero.belongings.backpack) if (it instanceof TimeCrystal) all.add( (TimeCrystal) it );
		for (TimeCrystal c : all){
			addCrystals( c.stars, c.quantity() );
			c.detachAll( hero.belongings.backpack );
			Dungeon.quickslot.clearItem( c );
		}
	}

	//소환사는 다른 무기를 쓸 때만 힘이 2 더 필요함 — 소환서는 예외
	@Override
	public int STRReq( int lvl ){
		return super.STRReq( lvl ) - tamerPenalty();
	}

	public SummonVault vault(){
		if (vault == null) vault = new SummonVault();
		return vault;
	}
	public HashSet<String> legends(){ return legends; }
	public int contracts(){ return contracts; }
	public int mastery(){ return mastery; }

	//들고 있으면 (무기 칸)
	public static SummonTome equipped( Hero hero ){
		if (hero == null || hero.belongings == null) return null;
		if (hero.belongings.weapon instanceof SummonTome) return (SummonTome) hero.belongings.weapon;
		if (hero.belongings.secondWep instanceof SummonTome) return (SummonTome) hero.belongings.secondWep;
		return null;
	}

	//들고 있든 가방에 있든
	public static SummonTome held( Hero hero ){
		if (hero == null || hero.belongings == null) return null;
		return hero.belongings.getItem( SummonTome.class );
	}

	//예전 유물(ContractRing)에서 옮겨 옴
	public static SummonTome from( ContractRing r ){
		SummonTome t = new SummonTome();
		t.vault = r.vault();
		t.mastery = r.mastery();
		t.masteryExp = r.masteryExp();
		t.contracts = r.contracts();
		t.legends.addAll( r.legends() );
		t.level( r.level() );
		t.vault().level( t.level() );
		t.identify();
		return t;
	}

	// ── 무기 능력치: 공격은 약하고 방어가 강함
	@Override
	public int min( int lvl ){
		return 1 + lvl;
	}

	@Override
	public int max( int lvl ){
		return 7 + 2 * lvl;
	}

	@Override
	public int defenseFactor( Char owner ){
		return 2 + buffedLvl();
	}

	//손에 든 소환서가 막는 마법 피해
	public static int magicBlock( Hero hero ){
		SummonTome t = equipped( hero );
		if (t == null) return 0;
		return Random.NormalIntRange( 1, 3 + t.buffedLvl() );
	}

	// ── 행동
	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		actions.add( AC_BOOK );
		actions.add( AC_CONTRACT );
		if (isEquipped( hero ) && level() >= SKILL_LVL) actions.add( AC_SKILL );
		if (isEquipped( hero ) && level() >= ULT_LVL) actions.add( AC_ULT );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ){
		if (action.equals( AC_SKILL )){
			String n = Messages.get( this, "ac_skill" );
			return skillCd > 0 ? n + " (" + skillCd + ")" : n;
		}
		if (action.equals( AC_ULT )){
			String n = Messages.get( this, "ac_ult" );
			return ultCd > 0 ? n + " (" + ultCd + ")" : n;
		}
		return super.actionName( action, hero );
	}

	@Override
	public String defaultAction(){
		return AC_BOOK;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_CONTRACT )){
			GameScene.show( new WndContract( this ) );
		} else if (action.equals( AC_BOOK )){
			GameScene.show( new WndSummonBook( vault() ) );
		} else if (action.equals( AC_SKILL )){
			bond( hero );
		} else if (action.equals( AC_ULT )){
			advent( hero );
		}
	}

	//전용기 '차원 결속': 나와 있는 소환수 모두 체력 25% 회복 + 체력 15%만큼 보호막 + 5턴 가속
	private void bond( Hero hero ){
		if (skillCd > 0){ GLog.w( Messages.get( this, "cooldown", skillCd ) ); return; }
		ArrayList<Mob> out = TamerPartner.activePartners();
		if (out.isEmpty()){ GLog.w( Messages.get( this, "none_out" ) ); return; }
		for (Mob m : out){
			int heal = Math.round( m.HT * 0.25f );
			m.HP = Math.min( m.HT, m.HP + heal );
			Buff.affect( m, Barrier.class ).setShield( Math.round( m.HT * 0.15f ) );
			Buff.prolong( m, Haste.class, 5f );
			if (m.sprite != null){
				m.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 4 );
				m.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 6 );
				hero.sprite.parent.add( new Lightning( hero.sprite.center(), m.sprite.center(), null ) );
			}
		}
		skillCd = SKILL_CD;
		//계약의 소환사: 차원 결속이 지휘력 1을 되돌려 줌
		com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CommandOrders co = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CommandOrders.get( hero );
		if (co != null) co.regain( 1f );
		GLog.p( Messages.get( this, "skill_used" ) );
		Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 1.2f );
		hero.sprite.operate( hero.pos );
		hero.spendAndNext( 1f );
		updateQuickslot();
	}

	//궁극기 '이차원 강림': 12턴 동안 나와 있는 소환수가 공격력 1.5배·받는 피해 40% 감소,
	//그리고 보이는 적 모두에게 차원의 틈이 열려 마법 피해
	private void advent( Hero hero ){
		if (ultCd > 0){ GLog.w( Messages.get( this, "cooldown", ultCd ) ); return; }
		ArrayList<Mob> out = TamerPartner.activePartners();
		if (out.isEmpty()){ GLog.w( Messages.get( this, "none_out" ) ); return; }
		for (Mob m : out){
			Buff.affect( m, Advent.class, Advent.DURATION );
			if (m.sprite != null){
				m.sprite.emitter().burst( ShadowParticle.UP, 12 );
				m.sprite.emitter().burst( Speck.factory( Speck.STAR ), 8 );
			}
		}
		int lvl = buffedLvl();
		for (Mob e : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (e.alignment != Char.Alignment.ENEMY || !e.isAlive() || !Dungeon.level.heroFOV[e.pos]) continue;
			e.damage( Random.NormalIntRange( 4 + lvl, 8 + 2 * lvl ), this );
			if (e.sprite != null) e.sprite.emitter().burst( ShadowParticle.CURSE, 8 );
		}
		ultCd = ULT_CD;
		GLog.p( Messages.get( this, "ult_used" ) );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 0.7f );
		GameScene.flash( 0x6040C0 );
		hero.sprite.operate( hero.pos );
		hero.spendAndNext( 1f );
		updateQuickslot();
	}

	//소환서 속 휴식과 함께 매 턴 (SummonVault.restTick)
	public void tick(){
		if (skillCd > 0) skillCd--;
		if (ultCd > 0) ultCd--;
	}

	public static class Advent extends FlavourBuff {
		public static final float DURATION = 12f;
		{
			type = buffType.POSITIVE;
			announced = true;
		}
		@Override
		public int icon(){ return BuffIndicator.UPGRADE; }
		@Override
		public void tintIcon( com.watabou.noosa.Image icon ){ icon.hardlight( 0x9070FF ); }
		@Override
		public String desc(){ return Messages.get( this, "desc", dispTurns() ); }
		@Override
		public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		@Override
		public void fx( boolean on ){
			if (on) target.sprite.add( com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite.State.SHIELDED );
			else target.sprite.remove( com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite.State.SHIELDED );
		}
	}

	// ── 계약 (WndContract에서 고른 주문서들을 바침)
	public void offer( Hero hero, Map<Item, Integer> picks ){
		int n = 0;
		for (Map.Entry<Item, Integer> e : picks.entrySet()){
			Item it = e.getKey();
			int q = Math.min( e.getValue(), it.quantity() );
			if (!(it instanceof Scroll) || q <= 0 || !hero.belongings.contains( it )) continue;
			if (q >= it.quantity()) it.detachAll( hero.belongings.backpack );
			else it.split( q );
			n += q;
		}
		if (n <= 0) return;
		contracts += n;
		int made = 0;
		while (contracts >= PER_SCROLL){
			contracts -= PER_SCROLL;
			made++;
		}
		int ink = hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.ARCANE_INK );
		if (ink > 0){
			int extra = 0;
			for (int i = 0; i < made; i++) if (Random.Float() < 0.1f * ink) extra++;
			made += extra;
		}
		if (made > 0){
			SummonScroll s = new SummonScroll();
			s.quantity( made );
			if (!s.collect( hero.belongings.backpack )) Dungeon.level.drop( s, hero.pos ).sprite.drop();
			GLog.p( Messages.get( ContractRing.class, "made", made ) );
			Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 1.1f );
		} else {
			GLog.i( Messages.get( ContractRing.class, "stored", contracts, PER_SCROLL ) );
			Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.6f, 1.4f );
		}
		if (hero.sprite != null){
			hero.sprite.operate( hero.pos );
			hero.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 6 );
		}
		hero.spendAndNext( 1f );
		updateQuickslot();
	}

	//들고 소환하면 숙련이 쌓임: 다음 숙련까지 (2 + 숙련)번
	public void onSummon( Hero hero ){
		if (mastery >= MASTERY_CAP) return;
		masteryExp++;
		if (masteryExp >= 2 + mastery){
			masteryExp = 0;
			mastery++;
			GLog.p( Messages.get( ContractRing.class, "levelup", mastery ) );
			if (hero.sprite != null) hero.sprite.emitter().burst( Speck.factory( Speck.STAR ), 8 );
		}
		updateQuickslot();
	}

	// ── 강화
	@Override
	public Item upgrade( boolean enchant ){
		super.upgrade( enchant );
		vault().level( level() );
		vault().refreshPartners();
		if (level() == SKILL_LVL) GLog.p( Messages.get( this, "unlock_skill" ) );
		if (level() == ULT_LVL) GLog.p( Messages.get( this, "unlock_ult" ) );
		return this;
	}

	@Override
	public String desc(){
		float[] o = Summoning.odds( mastery );
		String d = Messages.get( this, "desc", PER_SCROLL, contracts, PER_SCROLL, vault().count(),
				Math.round( (com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.powerBonus() - 1f) * 100 ), TamerPartner.maxOut() );
		d += "\n\n" + Messages.get( this, "defense", 2 + buffedLvl(), 3 + buffedLvl() );
		d += "\n\n" + Messages.get( this, level() >= SKILL_LVL ? "skill_on" : "skill_off", SKILL_LVL, SKILL_CD );
		d += "\n" + Messages.get( this, level() >= ULT_LVL ? "ult_on" : "ult_off", ULT_LVL, ULT_CD );
		d += "\n\n" + Messages.get( ContractRing.class, "odds", mastery, fmt( o[0] ), fmt( o[1] ), fmt( o[2] ), fmt( o[3] ), fmt( o[4] ) );
		if (mastery < MASTERY_CAP) d += "\n" + Messages.get( ContractRing.class, "next", 2 + mastery - masteryExp );
		return d;
	}

	private static String fmt( float v ){
		return (Math.abs( v - Math.round( v ) ) < 0.05f) ? Integer.toString( Math.round( v ) ) : String.format( java.util.Locale.ROOT, "%.1f", v );
	}

	@Override
	public String status(){
		return Messages.format( "%d/%d", contracts, PER_SCROLL );
	}

	@Override
	public Item random(){
		return this;
	}

	@Override
	public int value(){
		return 0;
	}

	@Override
	public boolean isIdentified(){
		return true;
	}

	private static final String VAULT = "vault", MASTERY = "mastery", MASTERY_EXP = "mastery_exp", LEGENDS = "legends",
			CONTRACTS = "contracts", SKILL_CD_K = "skill_cd", ULT_CD_K = "ult_cd", CRYSTALS = "crystals";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( VAULT, vault() );
		bundle.put( MASTERY, mastery );
		bundle.put( MASTERY_EXP, masteryExp );
		bundle.put( CONTRACTS, contracts );
		bundle.put( SKILL_CD_K, skillCd );
		bundle.put( ULT_CD_K, ultCd );
		bundle.put( CRYSTALS, crystals );
		bundle.put( LEGENDS, legends.toArray( new String[0] ) );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		Object v = bundle.get( VAULT );
		if (v instanceof SummonVault) vault = (SummonVault) v;
		mastery = bundle.getInt( MASTERY );
		masteryExp = bundle.getInt( MASTERY_EXP );
		contracts = bundle.getInt( CONTRACTS );
		skillCd = bundle.getInt( SKILL_CD_K );
		ultCd = bundle.getInt( ULT_CD_K );
		if (bundle.contains( CRYSTALS )){
			int[] c = bundle.getIntArray( CRYSTALS );
			for (int i = 0; i < crystals.length && i < c.length; i++) crystals[i] = c[i];
		}
		legends.clear();
		if (bundle.contains( LEGENDS )) for (String n : bundle.getStringArray( LEGENDS )) legends.add( n );
		vault().level( level() );
	}
}
