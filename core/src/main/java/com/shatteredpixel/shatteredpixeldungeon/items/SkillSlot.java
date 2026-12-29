/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 퀵슬롯에 넣은 기술 하나 (12-29 밤, 사용자 요청): 마도사의 마법이나 기사단장의 검술 기술.
 * 가방에는 들어가지 않고 퀵슬롯에만 있음 — 저장은 QuickSlot.storePlaceholders
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.AnotherMode;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.QuickSlot;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

public class SkillSlot extends Item {

	public static final String AC_USE = "USE";

	//ItemSprite가 이 번호부터는 마법·기술 아이콘 그림을 씀
	public static final int SPELL_IMAGE = 900000, ART_IMAGE = 910000;

	{
		defaultAction = AC_USE;
		stackable = false;
		levelKnown = cursedKnown = true;
	}

	private MageSpell spell = null;
	private SwordArt art = null;

	//불러올 때 씀
	public SkillSlot(){}

	public SkillSlot( MageSpell s ){ spell = s; }
	public SkillSlot( SwordArt a ){ art = a; }

	public MageSpell spell(){ return spell; }
	public SwordArt art(){ return art; }

	public Image icon(){ return spell != null ? spell.icon( true ) : new HeroIcon( art == null ? HeroIcon.NONE : art.icon() ); }

	public boolean same( SkillSlot o ){ return o != null && o.spell == spell && o.art == art; }

	//지금 이 영웅이 익히고 있는 것인지
	public boolean owned( Hero hero ){
		if (spell != null) return AnotherMode.isMagus( hero ) && spell.owned( hero );
		Swordsmanship s = Swordsmanship.of( hero );
		return art != null && s != null && s.style() == art.style;
	}

	//지금 바로 쓸 수 있는지 (흐리게 보일지)
	public boolean usable( Hero hero ){
		return spell != null ? MageCast.canUse( hero, spell ) : art != null && art.canUse( hero );
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> l = new ArrayList<>();
		l.add( AC_USE );
		return l;
	}

	@Override
	public String actionName( String action, Hero hero ){ return action.equals( AC_USE ) ? Messages.get( this, "ac_use" ) : super.actionName( action, hero ); }

	@Override
	public void execute( Hero hero, String action ){
		if (!action.equals( AC_USE ) || !owned( hero )) return;
		if (spell != null) MageCast.use( hero, spell );
		else art.use( hero );
	}

	//조준한 채 같은 칸을 한 번 더 누를 때 겨눌 자리
	@Override
	public int targetingPos( Hero user, int dst ){ return spell != null ? MageCast.aimPos( user, dst ) : dst; }

	@Override public int image(){ return spell != null ? SPELL_IMAGE + spell.ordinal() : art != null ? ART_IMAGE + art.icon() : super.image(); }
	@Override public String name(){ return spell != null ? spell.title() : art != null ? art.title() : ""; }
	@Override public String desc(){ return spell != null ? spell.desc( Dungeon.hero, MageCast.lvl( Dungeon.hero ) ) : art != null ? art.desc( Dungeon.hero ) : ""; }

	//왼쪽 위 숫자: 마나나 기세 (블링크는 다시 쓸 때까지의 턴)
	@Override
	public String status(){
		if (Dungeon.hero == null) return null;
		if (spell == null) return art == null ? null : Integer.toString( art.cost );
		Mana m = Mana.of( Dungeon.hero );
		return spell == MageSpell.BLINK && m != null && m.blinkCd > 0 ? m.blinkCd + "t" : Integer.toString( spell.cost( Dungeon.hero ) );
	}

	//그 숫자의 빛깔
	public int statusColor(){ return spell != null ? 0x9CE0FF : 0xFFB070; }

	@Override public boolean isUpgradable(){ return false; }
	@Override public boolean isIdentified(){ return true; }
	@Override public boolean isSimilar( Item item ){ return item instanceof SkillSlot && same( (SkillSlot) item ); }
	@Override public boolean keptThroughLostInventory(){ return true; }
	@Override public Item random(){ return this; }
	@Override public int value(){ return 0; }

	// ───── 퀵슬롯에 넣고 빼기 ─────

	//넣을 기술이 있는 영웅인지
	public static boolean available( Hero hero ){ return AnotherMode.isMagus( hero ) && Mana.of( hero ) != null || Swordsmanship.of( hero ) != null; }

	//가방 창에 붙는 탭의 그림
	public static Image tabIcon( Hero hero ){
		return AnotherMode.isMagus( hero ) ? new ItemSprite( ItemSpriteSheet.ARCANE_TOME ) : new HeroIcon( Swordsmanship.of( hero ).actionIcon() );
	}

	//기술을 골라 slot번 칸에 넣는 창
	public static void pick( Hero hero, int slot ){
		if (!available( hero )) return;
		if (AnotherMode.isMagus( hero )) GameScene.show( new WndMageSpells( ArcaneTome.held( hero ), hero, WndMageSpells.PICK, slot ) );
		else GameScene.show( new WndSwordArts( Swordsmanship.of( hero ), hero, slot ) );
	}

	private static SkillSlot at( int i ){
		Item it = Dungeon.quickslot.getItem( i );
		return it instanceof SkillSlot ? (SkillSlot) it : null;
	}

	private static int find( SkillSlot s ){
		for (int i = 0; i < QuickSlot.SIZE; i++) if (at( i ) != null && at( i ).same( s )) return i;
		return -1;
	}

	//들어 있는 칸 (없으면 -1)
	public static int find( MageSpell s ){ return find( new SkillSlot( s ) ); }
	public static int find( SwordArt a ){ return find( new SkillSlot( a ) ); }
	public int slot(){ return find( this ); }

	//같은 기술은 한 칸에만
	public static void put( int slot, SkillSlot s ){
		int old = find( s );
		if (old != -1) Dungeon.quickslot.clearSlot( old );
		Dungeon.quickslot.setSlot( slot, s );
		updateQuickslot();
	}

	public static void clear( int slot ){
		Dungeon.quickslot.clearSlot( slot );
		updateQuickslot();
	}

	//대마법사가 다른 마법으로 바꿔 새김
	public static void replace( MageSpell from, MageSpell to ){
		int i = from == null ? -1 : find( from );
		if (i != -1) put( i, new SkillSlot( to ) );
	}

	//더는 쓸 수 없는 기술을 뺌 (전직이 바뀌었을 때)
	public static void sweep( Hero hero ){
		for (int i = 0; i < QuickSlot.SIZE; i++) if (at( i ) != null && !at( i ).owned( hero )) Dungeon.quickslot.clearSlot( i );
		updateQuickslot();
	}

	//마나나 기세가 바뀌면 칸의 밝기와 숫자를 다시 그림
	public static void refresh(){
		for (int i = 0; i < QuickSlot.SIZE; i++) if (at( i ) != null){
			updateQuickslot();
			return;
		}
	}

	@Override
	public void storeInBundle( Bundle b ){
		super.storeInBundle( b );
		if (spell != null) b.put( "spell", spell.name() );
		if (art != null) b.put( "art", art.name() );
	}

	@Override
	public void restoreFromBundle( Bundle b ){
		super.restoreFromBundle( b );
		spell = b.contains( "spell" ) ? MageSpell.load( b.getString( "spell" ) ) : null;
		art = null;
		if (b.contains( "art" )) for (SwordArt a : SwordArt.values()) if (a.name().equals( b.getString( "art" ) )) art = a;
	}
}
