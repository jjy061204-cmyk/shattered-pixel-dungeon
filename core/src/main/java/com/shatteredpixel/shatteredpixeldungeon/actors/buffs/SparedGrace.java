/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 보은 (12-27, 사용자 요청): 광장의 보스를 살려 보냈으면, 어두운 그림자와 싸울 때 그 보스가 돌아와 건네는 힘. 보스마다 하나.
 *  그가 물러난 뒤에도 이어지고, 그림자가 스러지면 사라짐. 피해를 늘리는 힘은 그림자가 피해를 받는 곳(DarkShadow.guard) 한 곳에서 셈 —
 *  활·마법·동료·소환수로 싸우는 직업도 똑같이 덕을 보게
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Astrologer;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.ChosenHero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Dragoon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.ElfArcher;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.GuildMaster;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalCommander;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Saint;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.TowerArchmage;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.SpellSprite;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class SparedGrace extends Buff {

	{
		type = buffType.POSITIVE;   //이름은 give 에서 띄움 (누구의 힘인지 정해진 다음에)
		revivePersists = true;
	}

	public enum Kind {
		GUARD ( RoyalCommander.class, BuffIndicator.LIGHT_SHIELD, 0xFFFFFF ),   //받는 피해 감소
		MANA  ( TowerArchmage.class,  BuffIndicator.RECHARGING,   0x50D0F0 ),   //마나와 마법 막대
		EDGE  ( GuildMaster.class,    BuffIndicator.PREPARATION,  0xB888F0 ),   //급소
		WIND  ( ElfArcher.class,      BuffIndicator.MOMENTUM,     0x90F070 ),   //이동 속도와 명중
		ANKH  ( ChosenHero.class,     BuffIndicator.ANKH,         0xFFFFFF ),   //한 번 버팀
		PRAYER( Saint.class,          BuffIndicator.HEALING,      0xFFE890 ),   //조금씩 회복
		ROAR  ( Dragoon.class,        BuffIndicator.WEAPON,       0x70B0F0 ),   //아군 모두의 피해
		CARDS ( Astrologer.class,     105,                        0xFFFFFF );   //점패를 한 장씩

		final Class<? extends Champion> from;
		final int icon, color;
		Kind( Class<? extends Champion> from, int icon, int color ){ this.from = from; this.icon = icon; this.color = color; }
	}

	public static final float GUARD_TAKEN = 0.8f, ROAR_DEALT = 1.2f, WIND_SPEED = 1.25f;
	public static final float MANA_EXTRA = 2f, WAND_EXTRA = 0.1f;   //마나는 원래 속도의 두 배를 더 (모두 3배), 마법 막대는 10턴에 1
	public static final int EDGE_ONE_IN = 4;
	public static final int PRAY_TURNS = 5;
	public static final float PRAY_HEAL = 0.04f;
	public static final int CARD_TURNS = 10;
	public static final float SUN_DEALT = 1.3f, MOON_TAKEN = 0.7f, STAR_HEAL = 0.1f;
	public static final float ANKH_HP = 0.25f;

	//뽑힌 점패
	private static final int STAR = 0, MOON = 1, SUN = 2;
	private static final String[] CARD = { "star", "moon", "sun" };

	private Kind kind = Kind.GUARD;
	private int card = -1, left = 0;

	public Kind kind(){ return kind; }

	public static void give( Hero hero, Champion from ){
		SparedGrace g = Buff.affect( hero, SparedGrace.class );
		for (Kind k : Kind.values()) if (k.from.isInstance( from )) g.kind = k;
		g.left = g.kind == Kind.PRAYER ? PRAY_TURNS : 0;
		if (hero.sprite != null) hero.sprite.showStatus( CharSprite.POSITIVE, g.name() );
		BuffIndicator.refreshHero();
	}

	private static boolean has( Char ch, Kind k ){
		SparedGrace g = ch == null ? null : ch.buff( SparedGrace.class );
		return g != null && g.kind == k;
	}

	private static boolean drawn( Char ch, int card ){
		SparedGrace g = ch == null ? null : ch.buff( SparedGrace.class );
		return g != null && g.kind == Kind.CARDS && g.card == card;
	}

	@Override
	public boolean act() {
		if (!(Dungeon.level instanceof CitadelSquareLevel) || !((CitadelSquareLevel) Dungeon.level).darkFight()){
			detach();
			return true;
		}
		spend( TICK );
		if (!target.isAlive()) return true;
		switch (kind){
			case MANA: {
				Mana m = target.buff( Mana.class );
				if (m != null) m.gain( MANA_EXTRA * m.max() / Mana.FULL_TURNS );
				for (Wand.Charger c : target.buffs( Wand.Charger.class )) c.gainCharge( WAND_EXTRA );
				break;
			}
			case PRAYER:
				if (--left > 0) break;
				left = PRAY_TURNS;
				heal( PRAY_HEAL );
				break;
			case CARDS:
				if (--left > 0) break;
				left = CARD_TURNS;
				draw();
				break;
			default: break;
		}
		return true;
	}

	private void heal( float part ){
		int n = Math.min( target.HT - target.HP, Math.round( target.HT * part ) );
		if (n <= 0) return;
		target.HP += n;
		if (target.sprite != null) target.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.HEALING );
	}

	//방금 나온 것과 다른 패
	private void draw(){
		card = card == -1 ? Random.Int( 3 ) : (card + 1 + Random.Int( 2 )) % 3;
		if (target.sprite != null) target.sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, CARD[card] ) );
		Sample.INSTANCE.play( Assets.Sounds.READ, 0.7f, 1.2f );
		if (card == STAR) heal( STAR_HEAL );
		BuffIndicator.refreshHero();
	}

	// ───── 묻는 곳 ─────

	//영웅이 받는 피해
	public static int taken( Hero hero, int dmg ){
		if (dmg <= 0) return dmg;
		float k = has( hero, Kind.GUARD ) ? GUARD_TAKEN : drawn( hero, MOON ) ? MOON_TAKEN : 1f;
		return k == 1f ? dmg : Math.max( 1, Math.round( dmg * k ) );
	}

	//어두운 그림자가 받는 피해 (누가 입히든)
	public static int dealt( Champion shadow, int dmg, Object src ){
		Hero hero = Dungeon.hero;
		if (dmg <= 0) return dmg;
		if (has( hero, Kind.ROAR )) return Math.round( dmg * ROAR_DEALT );
		if (drawn( hero, SUN )) return Math.round( dmg * SUN_DEALT );
		//아주 작은 지속 피해에는 붙지 않음
		if (has( hero, Kind.EDGE ) && dmg >= 5 && !(src instanceof Champion) && Random.Int( EDGE_ONE_IN ) == 0){
			if (shadow.sprite != null) shadow.sprite.showStatus( Kind.EDGE.color, Messages.get( SparedGrace.class, "crit" ) );
			return dmg * 2;
		}
		return dmg;
	}

	public static float speed( Hero hero ){ return has( hero, Kind.WIND ) ? WIND_SPEED : 1f; }

	//바람이 공격을 이끌어 반드시 명중함
	public static boolean sure( Char ch ){ return ch == Dungeon.hero && has( ch, Kind.WIND ); }

	//용사의 앙크: 한 번 버팀
	public static boolean tryRevive( Hero hero ){
		if (!has( hero, Kind.ANKH )) return false;
		hero.buff( SparedGrace.class ).detach();
		hero.interrupt();
		hero.HP = Math.max( 1, Math.round( hero.HT * ANKH_HP ) );
		Buff.prolong( hero, Invulnerability.class, 2f );
		SpellSprite.show( hero, SpellSprite.ANKH );
		GameScene.flash( 0x80FFE080 );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
		GLog.w( Messages.get( SparedGrace.class, "revive" ) );
		return true;
	}

	// ───── 보이는 것 ─────

	@Override
	public int icon() { return kind == Kind.CARDS && card != -1 ? kind.icon + card : kind.icon; }

	@Override
	public void tintIcon( Image icon ) {
		if (kind.color != 0xFFFFFF) icon.hardlight( kind.color );
		else icon.resetColor();
	}

	@Override
	public String iconTextDisplay() { return kind == Kind.CARDS ? Integer.toString( left ) : ""; }

	private String key(){ return kind.name().toLowerCase( java.util.Locale.ENGLISH ); }

	@Override
	public String name() { return Messages.get( this, key() + "_name" ); }

	@Override
	public String desc() {
		String d = Messages.get( this, kind == Kind.MANA && target.buff( Mana.class ) != null ? "mana_magus" : key() + "_desc" );
		if (kind == Kind.CARDS && card != -1) d += "\n\n" + Messages.get( this, "card", Messages.get( this, CARD[card] ), left );
		return d + "\n\n" + Messages.get( this, "lasts" );
	}

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "kind", kind );
		b.put( "card", card );
		b.put( "left", left );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		kind = b.getEnum( "kind", Kind.class );
		card = b.getInt( "card" );
		left = b.getInt( "left" );
	}
}
