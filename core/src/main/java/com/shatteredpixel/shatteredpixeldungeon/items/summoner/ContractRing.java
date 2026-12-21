/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * (12-22 아침부터 쓰지 않음 — 저장을 불러오면 무기 SummonTome으로 옮겨짐. 아래는 예전 설명)
 * 『이차원 소환서』: 어나더 테이머 '소환사'의 전용 유물 (예전 이름 계약 반지 — 클래스 이름은 저장 호환 때문에 그대로)
 *  - 소환수 저장: 소환수는 이 책 속에 담김 (vault — 담는 수 제한 없음, TamingCapsule.get()이 이 책의 저장소를 돌려줌)
 *  - 계약: 고른 주문서들을 바치면 장수만큼 계약이 쌓이고, 5장마다 소환 주문서 한 장 (남는 장수는 이어짐) — WndContract
 *  - 숙련: 끼고 소환하면 숙련이 쌓여 최대 5 — 숙련마다 높은 별 소환수가 나올 확률이 오름 (Summoning.odds)
 *  - 강화: 테이밍 캡슐처럼 강화 주문서로 강화 (소환수 체력·공격력 +10%씩, +5부터 한 마리 더 꺼냄)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.Scroll;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndContract;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndSummonBook;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.Map;

public class ContractRing extends Artifact {

	public static final String AC_CONTRACT = "CONTRACT";
	public static final String AC_BOOK = "BOOK";
	public static final int PER_SCROLL = 5;
	public static final int MASTERY_CAP = 5;

	{
		image = ItemSpriteSheet.SUMMON_TOME;
		levelCap = 99;
		chargeCap = PER_SCROLL;      //charge = 쌓인 계약(주문서 장수) → 가방 칸에 'N/5'
		charge = 0;
		unique = true;
		bones = false;
		defaultAction = AC_BOOK;
	}

	//소환수 저장소 (책 속)
	private SummonVault vault = new SummonVault();
	//숙련 (끼고 소환할수록, 최대 5) — 별 확률
	private int mastery = 0;
	//한 번 나온 5성 전설(종 클래스 이름) — 같은 전설은 다시 나오지 않음
	private final HashSet<String> legends = new HashSet<>();
	public HashSet<String> legends(){ return legends; }
	private int masteryExp = 0;

	public SummonVault vault(){
		if (vault == null) vault = new SummonVault();
		return vault;
	}

	public int contracts(){
		return charge;
	}

	public int mastery(){
		return mastery;
	}

	public int masteryExp(){
		return masteryExp;
	}

	public static ContractRing equipped( Hero hero ){
		if (hero == null || hero.belongings == null) return null;
		return hero.belongings.artifact instanceof ContractRing ? (ContractRing) hero.belongings.artifact
				: hero.belongings.misc instanceof ContractRing ? (ContractRing) hero.belongings.misc : null;
	}

	//끼고 있든 가방에 있든
	public static ContractRing held( Hero hero ){
		if (hero == null || hero.belongings == null) return null;
		return hero.belongings.getItem( ContractRing.class );
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		actions.add( AC_BOOK );
		actions.add( AC_CONTRACT );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_CONTRACT )){
			SummonTome t = SummonTome.held( hero );
			if (t != null) GameScene.show( new WndContract( t ) );
		} else if (action.equals( AC_BOOK )){
			GameScene.show( new WndSummonBook( vault() ) );
		}
	}

	//WndContract에서 고른 주문서들을 바침 (주문서 → 바칠 장수)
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
		charge += n;
		int made = 0;
		while (charge >= PER_SCROLL){
			charge -= PER_SCROLL;
			made++;
		}
		//특성 '비전의 잉크': 만든 주문서마다 점수당 20% 확률로 한 장 더
		int ink = hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.ARCANE_INK );
		if (ink > 0){
			int extra = 0;
			for (int i = 0; i < made; i++) if (com.watabou.utils.Random.Float() < 0.2f * ink) extra++;
			made += extra;
		}
		if (made > 0){
			SummonScroll s = new SummonScroll();
			s.quantity( made );
			if (!s.collect( hero.belongings.backpack )) Dungeon.level.drop( s, hero.pos ).sprite.drop();
			GLog.p( Messages.get( ContractRing.class, "made", made ) );
			Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 1.1f );
		} else {
			GLog.i( Messages.get( ContractRing.class, "stored", charge, PER_SCROLL ) );
			Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.6f, 1.4f );
		}
		if (hero.sprite != null){
			hero.sprite.operate( hero.pos );
			hero.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 6 );
		}
		hero.spendAndNext( 1f );
		updateQuickslot();
	}

	//끼고 소환하면 숙련이 쌓임: 다음 숙련까지 (2 + 숙련)번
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

	// ── 강화 (테이밍 캡슐과 같은 효과: 소환수 체력·공격력 +10%씩, +5부터 한 마리 더)
	@Override
	public boolean isUpgradable(){
		return true;
	}

	@Override
	public Item upgrade(){
		int outBefore = TamerPartner.maxOut();
		super.upgrade();
		vault().level( level() );
		vault().refreshPartners();
		GLog.p( Messages.get( ContractRing.class, "upgraded", Math.round( (com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.powerBonus() - 1f) * 100 ) ) );
		if (TamerPartner.maxOut() > outBefore){
			GLog.p( Messages.get( ContractRing.class, "more_out", TamerPartner.maxOut() ) );
		}
		return this;
	}

	@Override
	public int visiblyUpgraded(){
		return level();
	}

	@Override
	public int buffedVisiblyUpgraded(){
		return level();
	}

	@Override
	public String desc(){
		float[] o = Summoning.odds( mastery );
		String d = Messages.get( this, "desc", PER_SCROLL, charge, PER_SCROLL, vault().count(),
				Math.round( (com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.powerBonus() - 1f) * 100 ), TamerPartner.maxOut() );
		d += "\n\n" + Messages.get( this, "odds", mastery, fmt( o[0] ), fmt( o[1] ), fmt( o[2] ), fmt( o[3] ), fmt( o[4] ) );
		if (mastery < MASTERY_CAP) d += "\n" + Messages.get( this, "next", 2 + mastery - masteryExp );
		return d;
	}

	private static String fmt( float v ){
		return (Math.abs( v - Math.round( v ) ) < 0.05f) ? Integer.toString( Math.round( v ) ) : String.format( java.util.Locale.ROOT, "%.1f", v );
	}

	@Override
	public String status(){
		return Messages.format( "%d/%d", charge, PER_SCROLL );
	}

	//끼고 있다는 표시만 하는 버프 (원작 유물처럼 끼면 붙음)
	@Override
	protected ArtifactBuff passiveBuff(){
		return new Pact();
	}

	public class Pact extends ArtifactBuff {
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

	private static final String VAULT = "vault", MASTERY = "mastery", MASTERY_EXP = "mastery_exp", LEGENDS = "legends";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( VAULT, vault() );
		bundle.put( MASTERY, mastery );
		bundle.put( MASTERY_EXP, masteryExp );
		bundle.put( LEGENDS, legends.toArray( new String[0] ) );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		if (bundle.contains( VAULT )){
			Object v = bundle.get( VAULT );
			if (v instanceof SummonVault) vault = (SummonVault) v;
		}
		if (bundle.contains( MASTERY )){
			mastery = bundle.getInt( MASTERY );
			masteryExp = bundle.getInt( MASTERY_EXP );
		} else {
			//예전 계약 반지: 소환으로 오른 강화가 숙련이 됨, 강화는 0부터
			mastery = Math.min( MASTERY_CAP, level() );
			masteryExp = exp;
			level( 0 );
		}
		vault().level( level() );
		legends.clear();
		if (bundle.contains( LEGENDS )) for (String n : bundle.getStringArray( LEGENDS )) legends.add( n );
	}
}
